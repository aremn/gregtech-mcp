"""Huygens: the Player's memory.

The Player does not write files. It keeps its memory through tools with fixed fields (huygens.tools), the arena
records what it saw of places (huygens.observe), a script builds the memory card every episode starts with
(huygens.card), and a curator session between sessions checks the memory against what really happened
(huygens.curator). Everything lives in one JSON file in the run's memory folder (huygens.store).
"""
