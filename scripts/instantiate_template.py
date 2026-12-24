#!/usr/bin/env python3
"""
Instantiate Template

Converts an AGET template into a working agent instance.
Creates agent-specific identity, directories, and initial configuration.

Part of AGET v3.6.0 - Template UX improvements.

Usage:
    python3 instantiate_template.py --template template-advisor-aget --name my-advisor-AGET
    python3 instantiate_template.py --template template-developer-aget --name project-dev-AGET --persona "Project Developer"
    python3 instantiate_template.py --list  # List available templates

Exit codes:
    0: Success
    1: Error
    2: Invalid arguments
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional, List

from migration_kit.template_payload import is_compiled_cache

# C-34-01 / gh#2445 — the scaffold's skill-description gate. Imported, never re-implemented:
# the audit and the gate must share one predicate or they drift, which is the gap that let
# 92 unroutable skills ship across 13 registered templates while a presence-only audit
# reported them present.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "verification"))
from validate_archetype_skills import agent_skill_defects  # noqa: E402


class SkillDescriptionDefect(Exception):
    """A shipped skill carries absent or invalid frontmatter. Scaffolding is refused."""


def _format_defects(defects: list, subject: str) -> str:
    lines = [f"{len(defects)} shipped skill(s) in {subject} have absent or invalid "
             f"frontmatter and would be invisible to description routing:"]
    for d in defects:
        lines.append(f"  [{d['defect']}] {d['path']}")
    lines.append("Repair the SKILL.md frontmatter at source. C-34-01 / gh#2445.")
    return "\n".join(lines)


class TemplateInstantiator:
    """Converts template to agent instance."""

    TEMPLATE_PREFIX = "template-"
    TEMPLATE_SUFFIX = "-aget"
    VALID_SUFFIXES = ("-aget", "-AGET")  # L480: -aget = internal KB, -AGET = external systems

    def __init__(self, template_path: Path, agent_name: str, agent_path: Path):
        self.template_path = template_path
        self.agent_name = agent_name
        self.agent_path = agent_path
        self.actions: List[Dict[str, Any]] = []

    def validate_template(self) -> Optional[str]:
        """Validate that source is a valid template."""
        if not self.template_path.exists():
            return f"Template not found: {self.template_path}"

        version_file = self.template_path / ".aget" / "version.json"
        if not version_file.exists():
            return f"Not an AGET template: missing .aget/version.json"

        try:
            with open(version_file) as f:
                version_data = json.load(f)
            if version_data.get("instance_type") != "template":
                return f"Not a template: instance_type is '{version_data.get('instance_type')}'"
        except json.JSONDecodeError as e:
            return f"Invalid version.json: {e}"

        return None

    def validate_agent_name(self) -> Optional[str]:
        """Validate agent name follows conventions.

        Per L480 (Write Scope Vocabulary):
          -aget = internal KB writes only (standard agents)
          -AGET = external system writes (repo managers, supervisors)
        """
        if not any(self.agent_name.endswith(suffix) for suffix in self.VALID_SUFFIXES):
            return f"Agent name must end with '-aget' (internal KB) or '-AGET' (external systems)"

        if self.agent_path.exists():
            return f"Agent directory already exists: {self.agent_path}"

        return None

    def _get_instance_type(self) -> str:
        """Determine instance type from agent name suffix."""
        if self.agent_name.endswith("-AGET"):
            return "AGET"
        return "aget"

    def instantiate(self, persona: Optional[str] = None, dry_run: bool = False) -> Dict[str, Any]:
        """Create agent instance from template."""
        results = {
            "template": self.template_path.name,
            "agent": self.agent_name,
            "path": str(self.agent_path),
            "dry_run": dry_run,
            "actions": [],
            "success": True,
            "error": None
        }

        try:
            # Step 0: Refuse a defective template BEFORE anything is written (C-34-01).
            # Placed pre-copy deliberately: a rejection that still leaves a half-built
            # agent on disk is not a rejection. Runs in dry-run too, so --dry-run reports
            # the refusal it would make.
            self._reject_defective_template()

            # Step 1: Copy template (excluding archive)
            self._copy_template(dry_run)

            # Step 2: Update version.json
            self._update_version_json(dry_run, persona)

            # Step 3: Update identity.json
            self._update_identity_json(persona, dry_run)

            # Step 4: Create session directories
            self._create_session_dirs(dry_run)

            # Step 5: Update manifest.yaml
            self._update_manifest(dry_run)

            # Step 6: Create CLAUDE.md symlink (SOP G3.6)
            self._create_claude_md_symlink(dry_run)

            # Step 7: Deploy session scripts (SOP G3.7)
            self._deploy_session_scripts(dry_run)

            # Step 8: Validate archetype skills (SOP G3.8)
            self._validate_archetype_skills(dry_run)

            # Step 9: Initialize git (optional)
            self._init_git(dry_run)

            results["actions"] = self.actions

        except Exception as e:
            results["success"] = False
            results["error"] = str(e)

        return results

    def _copy_template(self, dry_run: bool):
        """Copy template directory, excluding archive."""
        action = {
            "type": "copy_template",
            "source": str(self.template_path),
            "target": str(self.agent_path),
            "exclude": ["archive", ".aget/archive/", ".git/", "__pycache__/"]
        }
        self.actions.append(action)

        if not dry_run:
            # Custom copy that excludes certain directories
            self._copy_with_exclusions(
                self.template_path,
                self.agent_path,
                exclude_dirs={".git", "__pycache__", "archive"}
            )

    def _copy_with_exclusions(self, src: Path, dst: Path, exclude_dirs: set):
        """Copy tracked working-tree files, or a filtered walk for a non-git template.

        Caches are filtered at every depth; archive exclusion retains its original
        case-sensitive scope (top level and .aget/archive). Preserve symlinks.
        Preflight tracked inputs before creating any part of the destination.
        """
        excluded = {name.lower() for name in exclude_dirs if name != 'archive'} | {'.git'}

        def deliverable(path):
            if 'archive' in exclude_dirs and (path.parts[0] == 'archive' or path.parts[:2] == ('.aget', 'archive')):
                return False
            return not is_compiled_cache(path) and not any(p.lower() in excluded for p in path.parts)

        def copy_file(relative):
            target = dst / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src / relative, target, follow_symlinks=False)

        if (src / '.git').exists():  # directory or linked-worktree .git file
            result = subprocess.run(['git', '--no-optional-locks', '--no-lazy-fetch',
                                     '-C', str(src), 'ls-files', '--cached', '--stage', '-z'],
                                    capture_output=True, check=True, stdin=subprocess.DEVNULL)
            paths = []
            for raw in result.stdout.split(b'\0'):
                if raw:
                    metadata, _, name = raw.partition(b'\t')
                    relative = Path(os.fsdecode(name))
                    if not deliverable(relative):
                        continue
                    if metadata.split()[0] == b'160000':
                        raise ValueError(f'unsupported submodule: {relative}')
                    source = src / relative
                    if not source.is_symlink() and not source.is_file():
                        raise ValueError(f'tracked file unavailable: {relative}')
                    paths.append(relative)
            dst.mkdir(parents=True, exist_ok=True)
            for relative in paths:
                copy_file(relative)
            return

        dst.mkdir(parents=True, exist_ok=True)
        for root, dirs, files in os.walk(src, followlinks=False):
            relative_root = Path(root).relative_to(src)
            dirs[:] = [d for d in dirs if deliverable(relative_root / d)]
            (dst / relative_root).mkdir(parents=True, exist_ok=True)
            for name in dirs[:]:
                relative = relative_root / name
                if (src / relative).is_symlink():
                    copy_file(relative)
                    dirs.remove(name)
            for name in files:
                relative = relative_root / name
                if deliverable(relative):
                    copy_file(relative)

    def _update_version_json(self, dry_run: bool, persona: Optional[str] = None):
        """Update version.json for agent instance."""
        version_file = self.agent_path / ".aget" / "version.json"

        action = {
            "type": "update_version_json",
            "path": str(version_file.relative_to(self.agent_path)),
            "changes": {
                "instance_type": "template -> aget",
                "agent_name": self.agent_name,
                "instantiated_from": self.template_path.name,
                "instantiated_date": "today"
            }
        }
        self.actions.append(action)

        if not dry_run:
            with open(version_file) as f:
                data = json.load(f)

            # Update for instance — type derived from suffix (L480)
            data["instance_type"] = self._get_instance_type()
            data["agent_name"] = self.agent_name
            data["instantiated_from"] = self.template_path.name
            data["instantiated_date"] = datetime.now().strftime("%Y-%m-%d")

            # The templates that name their archetype in identity.json test an agent for a persona here.
            # Without --persona it is that archetype.
            identity_file = self.agent_path / ".aget" / "identity.json"
            archetype = json.loads(identity_file.read_text()).get("archetype") if identity_file.is_file() else None
            if archetype and not data.get("persona"):
                data["persona"] = persona or archetype.lower()

            # Add to migration history
            if "migration_history" not in data:
                data["migration_history"] = []
            data["migration_history"].append({
                "date": datetime.now().strftime("%Y-%m-%d"),
                "action": "instantiated",
                "from_template": self.template_path.name
            })

            with open(version_file, 'w') as f:
                json.dump(data, f, indent=2)

    def _update_identity_json(self, persona: Optional[str], dry_run: bool):
        """Update identity.json for agent instance."""
        identity_file = self.agent_path / ".aget" / "identity.json"

        action = {
            "type": "update_identity_json",
            "path": str(identity_file.relative_to(self.agent_path)),
            "changes": {
                "name": self.agent_name,
                "persona": persona or "(to be configured)"
            }
        }
        self.actions.append(action)

        if not dry_run:
            with open(identity_file) as f:
                data = json.load(f)

            # Update identity
            data["name"] = self.agent_name
            if persona:
                data["persona"] = persona

            # Mark as customizable
            data["_note"] = "Customize this identity for your specific use case"

            with open(identity_file, 'w') as f:
                json.dump(data, f, indent=2)

    def _create_session_dirs(self, dry_run: bool):
        """Create session directories for agent."""
        dirs_to_create = [
            "sessions",
            "knowledge",
            "planning"
        ]

        for dir_name in dirs_to_create:
            dir_path = self.agent_path / dir_name

            if not dir_path.exists():
                action = {
                    "type": "create_directory",
                    "path": dir_name,
                    "purpose": f"Agent {dir_name} storage"
                }
                self.actions.append(action)

                if not dry_run:
                    dir_path.mkdir(parents=True, exist_ok=True)
                    # Add .gitkeep
                    (dir_path / ".gitkeep").touch()

    def _update_manifest(self, dry_run: bool):
        """Update manifest.yaml for agent instance."""
        manifest_file = self.agent_path / "manifest.yaml"

        if manifest_file.exists():
            action = {
                "type": "update_manifest",
                "path": "manifest.yaml",
                "changes": ["Update agent name reference"]
            }
            self.actions.append(action)

            if not dry_run:
                with open(manifest_file) as f:
                    content = f.read()

                # Replace template name with agent name
                template_name = self.template_path.name
                content = content.replace(
                    f'name: "{template_name}"',
                    f'name: "{self.agent_name}"'
                )
                content = content.replace(
                    f"name: '{template_name}'",
                    f"name: '{self.agent_name}'"
                )

                with open(manifest_file, 'w') as f:
                    f.write(content)

    def _create_claude_md_symlink(self, dry_run: bool):
        """Create CLAUDE.md -> AGENTS.md symlink (SOP G3.6)."""
        agents_md = self.agent_path / "AGENTS.md"
        claude_md = self.agent_path / "CLAUDE.md"

        action = {
            "type": "create_symlink",
            "source": "AGENTS.md",
            "target": "CLAUDE.md",
            "purpose": "Claude Code discovers CLAUDE.md; symlink to AGENTS.md"
        }
        self.actions.append(action)

        if not dry_run:
            if agents_md.exists() and not claude_md.exists():
                claude_md.symlink_to("AGENTS.md")

    def _deploy_session_scripts(self, dry_run: bool):
        """Deploy canonical session scripts from aget/scripts/ (SOP G3.7)."""
        # Derive framework path from template location
        framework_path = self.template_path.parent
        canonical_scripts_dir = framework_path / "aget" / "scripts"

        scripts_to_deploy = ["wake_up.py", "wind_down.py"]
        scripts_dir = self.agent_path / "scripts"

        action = {
            "type": "deploy_session_scripts",
            "scripts": scripts_to_deploy,
            "source": str(canonical_scripts_dir),
            "target": str(scripts_dir)
        }
        self.actions.append(action)

        if not dry_run:
            scripts_dir.mkdir(parents=True, exist_ok=True)
            for script_name in scripts_to_deploy:
                src = canonical_scripts_dir / script_name
                dst = scripts_dir / script_name
                if src.exists() and not dst.exists():
                    shutil.copy2(src, dst)

    def _reject_defective_template(self):
        """C-34-01: refuse to scaffold from a template with unroutable skills.

        Pre-copy, so a refusal creates nothing. Absent AND invalid frontmatter both
        block, per the acceptance clause; there is deliberately no override flag.
        """
        defects = agent_skill_defects(self.template_path)
        if defects:
            raise SkillDescriptionDefect(
                _format_defects(defects, f"template {self.template_path.name}"))

    def _validate_archetype_skills(self, dry_run: bool):
        """Validate archetype skills (SOP G3.8).

        Skill COUNT and SKILL.md EXISTENCE remain warnings. Description defects BLOCK
        (C-34-01): a skill whose frontmatter is absent or unparseable is invisible to a
        routing consumer, so shipping it is not a warning-grade condition.
        """
        skills_dir = self.agent_path / ".claude" / "skills"

        action = {
            "type": "validate_archetype_skills",
            "skills_dir": str(skills_dir),
            "warnings": []
        }

        if not dry_run and skills_dir.exists():
            skill_count = sum(1 for d in skills_dir.iterdir() if d.is_dir())
            # Universal skills: 15, archetype-specific: 2-6
            if skill_count < 15:
                action["warnings"].append(
                    f"Only {skill_count} skills found (expected ≥15 universal)"
                )
            # Check for SKILL.md in each skill directory
            for skill_dir in sorted(skills_dir.iterdir()):
                if skill_dir.is_dir():
                    skill_md = skill_dir / "SKILL.md"
                    if not skill_md.exists():
                        action["warnings"].append(
                            f"Missing SKILL.md in {skill_dir.name}/"
                        )

            # Blocking half: the created agent must be routable.
            defects = agent_skill_defects(self.agent_path)
            action["description_defects"] = defects
            if defects:
                self.actions.append(action)
                raise SkillDescriptionDefect(
                    _format_defects(defects, f"agent {self.agent_name}"))

        self.actions.append(action)

    def _init_git(self, dry_run: bool):
        """Initialize git repository for agent."""
        action = {
            "type": "git_init",
            "path": str(self.agent_path),
            "note": "Optional: Initialize git repository"
        }
        self.actions.append(action)

        if not dry_run:
            # Don't actually init git - let user decide
            # Just note it in the actions
            pass


def list_templates(framework_path: Path) -> List[str]:
    """List available templates in framework."""
    templates = []
    if not framework_path.exists():
        return templates

    for item in framework_path.iterdir():
        if item.is_dir() and item.name.startswith("template-") and item.name.endswith("-aget"):
            templates.append(item.name)

    return sorted(templates)


def main():
    parser = argparse.ArgumentParser(
        description="Instantiate AGET template as working agent"
    )
    parser.add_argument(
        "--template", "-t",
        help="Template to instantiate (e.g., template-advisor-aget)"
    )
    parser.add_argument(
        "--name", "-n",
        help="Name for new agent (must end with -aget or -AGET)"
    )
    parser.add_argument(
        "--output", "-o",
        help="Output directory (default: current directory)"
    )
    parser.add_argument(
        "--persona", "-p",
        help="Initial persona description"
    )
    parser.add_argument(
        "--framework",
        help="Path to aget-framework (default: auto-detect)"
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List available templates"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would happen without making changes"
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Show detailed output"
    )

    args = parser.parse_args()

    # Detect framework path
    framework_path = None
    if args.framework:
        framework_path = Path(args.framework)
    else:
        # Try to find framework relative to script
        script_path = Path(__file__).resolve()
        possible_paths = [
            script_path.parent.parent.parent,  # aget-framework/aget/scripts -> aget-framework
            Path.cwd().parent,
            Path.cwd()
        ]
        for p in possible_paths:
            if (p / "template-worker-aget").exists():
                framework_path = p
                break

    # List mode
    if args.list:
        if not framework_path:
            print("Error: Cannot find aget-framework. Use --framework to specify.", file=sys.stderr)
            sys.exit(2)

        templates = list_templates(framework_path)
        if templates:
            print("Available templates:")
            for t in templates:
                print(f"  {t}")
        else:
            print("No templates found")
        sys.exit(0)

    # Validate required arguments
    if not args.template or not args.name:
        parser.error("--template and --name are required")

    # Resolve paths
    if args.template.startswith("/"):
        template_path = Path(args.template)
    elif framework_path:
        template_path = framework_path / args.template
    else:
        template_path = Path.cwd() / args.template

    output_dir = Path(args.output) if args.output else Path.cwd()
    agent_path = output_dir / args.name

    # Create instantiator
    instantiator = TemplateInstantiator(template_path, args.name, agent_path)

    # Validate
    error = instantiator.validate_template()
    if error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(2)

    error = instantiator.validate_agent_name()
    if error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(2)

    # Instantiate
    print(f"{'[DRY RUN] ' if args.dry_run else ''}Instantiating template...")
    print(f"  Template: {template_path.name}")
    print(f"  Agent: {args.name}")
    print(f"  Output: {agent_path}")
    if args.persona:
        print(f"  Persona: {args.persona}")
    print()

    results = instantiator.instantiate(persona=args.persona, dry_run=args.dry_run)

    if results["success"]:
        print("Actions:")
        for action in results["actions"]:
            action_type = action["type"]
            if action_type == "copy_template":
                print(f"  + Copy template (excluding archive)")
            elif action_type == "update_version_json":
                print(f"  * Update .aget/version.json (instance_type: aget)")
            elif action_type == "update_identity_json":
                print(f"  * Update .aget/identity.json (name: {args.name})")
            elif action_type == "create_directory":
                print(f"  + Create {action['path']}/")
            elif action_type == "update_manifest":
                print(f"  * Update manifest.yaml")
            elif action_type == "create_symlink":
                print(f"  + Create CLAUDE.md -> AGENTS.md symlink")
            elif action_type == "deploy_session_scripts":
                print(f"  + Deploy session scripts: {', '.join(action.get('scripts', []))}")
            elif action_type == "validate_archetype_skills":
                warnings = action.get("warnings", [])
                if warnings:
                    print(f"  ! Skill validation warnings:")
                    for w in warnings:
                        print(f"      - {w}")
                else:
                    print(f"  ✓ Archetype skills validated")
            elif action_type == "git_init":
                print(f"  ? Consider: git init (manual)")

            if args.verbose and action_type in ["update_version_json", "update_identity_json"]:
                for key, value in action.get("changes", {}).items():
                    print(f"      {key}: {value}")

        print()
        if args.dry_run:
            print("DRY RUN complete. Use without --dry-run to create agent.")
        else:
            print(f"SUCCESS: Agent created at {agent_path}")
            print()
            print("Next steps (automated by this script):")
            print(f"  ✓ Template copied and configured (G3.1)")
            print(f"  ✓ version.json updated (G3.3)")
            print(f"  ✓ CLAUDE.md symlink created (G3.6)")
            print(f"  ✓ Session scripts deployed (G3.7)")
            print(f"  ✓ Archetype skills validated (G3.8)")
            print()
            print("Manual post-instantiation steps (see SOP_aget_create.md):")
            print(f"  1. cd {agent_path}")
            print(f"  2. Copy domain specs to specs/ (G3.2: VOCABULARY.md, SPEC.md, METHODOLOGY.md)")
            print(f"  3. Edit .aget/identity.json — derive north_star from DOMAIN_SPEC.md (G3.4)")
            print(f"  4. Create AGENTS.md with agent-specific configuration (G3.5)")
            print(f"  5. Edit governance/CHARTER.md for agent-specific charter")
            print(f"  6. git init && git add . && git commit -m 'Initial agent'")
            print(f"  7. Run: python3 -m pytest tests/ -v  # Verify setup")
    else:
        print(f"ERROR: {results['error']}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
