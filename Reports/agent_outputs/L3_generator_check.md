# L3 generator static check (Python, no Unity)
- File: Assets/PocketMiner/Editor/PocketMinerGenerator.cs (8674 chars)
- Bracket balance, all 11 expression params, all 9 animator-only params, required APIs: FAIL ['missing param FactoryOpen', 'missing param TabletShow']
- Generated structure estimate: Tick 1 state + ALU Hub+Carry0..3 (5) + FX 1 = 7 states, 8 transitions (4 Hub->Carry, 4 Carry->Hub)
- NOT verified: compile in Unity, VRChat SDK API compatibility, runtime behaviour. Requires Unity 2022.3 + VRChat SDK3 on Windows.
