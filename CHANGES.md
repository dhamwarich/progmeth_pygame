# Changes

## 2026-04-23

### Lives reset consistency
- Centralized the default starting lives in `GameState` and ensured both new games and restarts use the same value.
- **Files**: `game/game_state.py`, `game/game.py`

### Typed wave configuration
- Replaced `WAVES` entries from untyped dicts to a typed `WaveConfig` dataclass to remove string-key access and reduce runtime `KeyError` risk.
- **Files**: `game/wave_manager.py`

### Data-driven sidebar tower cards
- Introduced a tower catalog as a single source of truth for tower UI metadata (kind/name/cost/desc/thumbnail) and construction.
- Sidebar now generates tower cards by iterating the catalog rather than hard-coding per-tower UI entries.
- **Files**: `game/tower_catalog.py` (new), `game/ui/sidebar.py`

### Refund logic moved out of `game.py`
- Moved refund calculation to the tower layer via `Tower.cost` and `Tower.refund_value()`.
- Removed the `isinstance`/`elif` refund chain from `game.py`.
- Tower placement now uses the catalog’s `cost` + `factory`.
- **Files**: `game/entities/tower.py`, `game/entities/projectile_tower.py`, `game/entities/splash_tower.py`, `game/game.py`

