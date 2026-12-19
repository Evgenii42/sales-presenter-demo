"""Use the proven native timeline builder with isolated architecture source/output paths."""
import pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
source=(ROOT/'tools/assemble-maria-courtyard-films.py').read_text(encoding='utf-8')
source=source.replace("content/meeting-2026-12-19/maria-courtyard-rebuild","content/meeting-2026-12-19/architecture-films").replace("outputs/maria-courtyard-film-rebuild-2026-12-19","outputs/architecture-films-2026-12-19").replace("motion-plan.json","story-plan.json").replace('Samolet Maria Courtyard Detail 2026-12-19','Samolet Architecture Drafts 2026-12-19').replace('Maria-courtyard-detail.drp','Architecture-drafts.drp').replace('RegisteredMariaAnnotations_','DraftOverlay_')
(ROOT/'outputs/architecture-films-2026-12-19').mkdir(exist_ok=True)
exec(compile(source,__file__,'exec'))
