"""Per-job patch inputs. Selection never grants source or variant approval."""
from dataclasses import dataclass
from types import MappingProxyType
import re


@dataclass(frozen=True)
class Variant:
    name: str | None
    version: int
    supports_css: bool

    def custom_design(self, settings):
        return self.supports_css and settings.get("patch_design") is True


VARIANTS = MappingProxyType({
    item.name: item for item in (
        Variant("standard", 802, False),
        Variant("speedy-802", 802, True),
        Variant("speedy-803", 803, True),
    )
})
# This isolated test edition allows only the reviewed Standard workflow.
PATCH_CHOICES = ("standard",)


def select_variant(name, configured_version):
    if name is None:
        # Legacy jobs use the configured version and may supply a style.
        return Variant(None, configured_version, True)
    if name not in PATCH_CHOICES:
        raise ValueError("choice_invalid")
    return VARIANTS[name]


@dataclass(frozen=True)
class PatchPlan:
    variant: Variant
    auto_fix: bool
    css: bytes | None

    @classmethod
    def capture(cls, variant, auto_fix, settings):
        from webif_style_patch import selected_patch_style

        if type(auto_fix) is not bool:
            raise ValueError("patch_auto_fix")
        css = None
        if variant.custom_design(settings):
            css = selected_patch_style(settings)
            if not isinstance(css, bytes) or not css:
                raise ValueError("choice_css_missing")
        return cls(variant, auto_fix, css)

    def apply_style(self, worktree):
        if self.css is not None:
            from webif_style_patch import embed_patch_style
            embed_patch_style(worktree, self.css)


@dataclass(frozen=True)
class PatchBase:
    """One integrated source tree. No mutable checkout or derived variant is cached."""
    tree: str
    merge_base: str
    mode: str
    source_commits: tuple[str, str]
    origin: tuple[str, str, str, str]

    @classmethod
    def capture(cls, integration, source_commits, origin):
        tree, base = integration["tree"], integration["base"]
        if (len(source_commits) != 2 or len(origin) != 4 or origin[3] != source_commits[0]
                or not all(re.fullmatch(r"[a-f0-9]{40}", oid) for oid in (tree, base, *source_commits))):
            raise ValueError("Invalid patch base")
        return cls(tree, base, integration["mode"], tuple(source_commits), tuple(origin))

    def derive_tree(self, plan, repo, git):
        # The existing integration service owns the signed extension rules.
        # Its output is a candidate only. The caller must still check it.
        from oscam_source_integration import integrate_addons
        return integrate_addons(
            repo, self.tree, git=git, emu_version=plan.variant.version,
            auto_fix=plan.auto_fix, source_commits=self.source_commits,
            origin=self.origin, variant=plan.variant.name,
        )
