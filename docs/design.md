# Tar Extractor: Design

## Aim

Collect tar without going back to empty a pit by hand. It should feel like the Sap Extractor, which does the same for sap.

## How It Works

- **The piece** is a copy of the Sap Extractor with a dark tint and tar effects (`Prefabs/TarExtractorPrefab.cs`), and `Extractor/TarExtractor.cs` in place of the game's `SapCollector`.
- **Where it can stand:** inside one of the game's tar pit locations (`TarPit1` to `TarPit3`). `TarPit` looks for the location, not for tar, so a drained pit still works. Outside one, or when the pit is full (`Max Per Pit`), the ghost turns red. `Player.PlacePiece` refuses too, in case something else lets it through.
- **Tar** is worked out from the time since the last check, so it also collects while nobody is near.
- **Collecting** is done by the owner of the piece, as with the Sap Extractor. Others send it an RPC, so two players at the same moment can't both get the tar.

## Saved Data

On the piece: `TarExtractor_level` (the tar in it) and `TarExtractor_lastTick` (when it last counted).

The mod adds a piece, so everyone needs it, and its settings follow the server.

## Decisions

- **The same cost as the Sap Extractor**, as it's the same machine.
- **No limit per pit by default**, so a later version never took anything away from a pit that was already built up.
- **The namespace is `TarExtractorMod`**, because `TarExtractor` is the class. That's why its `.editorconfig` differs from the other mods'.
