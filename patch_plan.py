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
# Only Standard is approved for named integration variants. Local Git exports are separate.
PATCH_CHOICES = ("standard",)


_APPROVAL_MESSAGES = {
    "de": ("Für die Addon-Integration ist nur die Variante Standard mit EMU 802 freigegeben.",
           "Der Ordner-Upload erfordert die Freigabe beider Varianten (speedy-802 und speedy-803)."),
    "en": ("Only the Standard variant with EMU 802 is approved for add-on integration.",
           "Folder upload requires approval for both variants (speedy-802 and speedy-803)."),
    "it": ("Per integrare i componenti aggiuntivi è autorizzata solo la variante Standard con EMU 802.",
           "Il caricamento della cartella richiede l’autorizzazione di entrambe le varianti (speedy-802 e speedy-803)."),
    "pl": ("Do integracji dodatków zatwierdzono tylko wariant Standard z EMU 802.",
           "Przesłanie folderu wymaga zatwierdzenia obu wariantów (speedy-802 i speedy-803)."),
    "tr": ("Eklenti entegrasyonu için yalnızca EMU 802 ile Standard seçeneği onaylanmıştır.",
           "Klasör yüklemek için her iki seçeneğin de (speedy-802 ve speedy-803) onaylanması gerekir."),
    "gr": ("Για την ενσωμάτωση προσθέτων έχει εγκριθεί μόνο η παραλλαγή Standard με EMU 802.",
           "Η μεταφόρτωση φακέλου απαιτεί έγκριση και των δύο παραλλαγών (speedy-802 και speedy-803)."),
    "es": ("Solo la variante Standard con EMU 802 está autorizada para integrar complementos.",
           "La subida de la carpeta requiere la autorización de ambas variantes (speedy-802 y speedy-803)."),
    "pt": ("Apenas a variante Standard com EMU 802 está autorizada para a integração de complementos.",
           "O envio da pasta requer a aprovação de ambas as variantes (speedy-802 e speedy-803)."),
}


def approval_message(language, *, upload=False):
    key = "gr" if language == "el" else language
    return _APPROVAL_MESSAGES.get(key, _APPROVAL_MESSAGES["en"])[int(upload)]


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
