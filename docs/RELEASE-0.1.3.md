# Racing Battle: C1 Grand Prix Recomp 0.1.3

Not released yet. I collect here what changes after [0.1.2](RELEASE-0.1.2.md).

- **Windows:** started from RecompLauncher, the game no longer has an empty console window beside it.
- **RecompLauncher** now knows that Play goes straight to the game.
- **Controllers:** many more get their right button layout at once, from the list that the community keeps, for example 8BitDo
  controllers in D-input mode, also when several of one model are connected. One that is not on the list joins when you press a button on it. If its buttons are in the
  wrong places, F1, Change keys swaps them. Tested with virtual controllers only.
- **Saving:** the copy of the memory card that is written to disk about a second after a save is now made in small parts, so that it does
  not hold up a picture.
- **A controller that comes back** after an empty battery or a loose cable belongs to the same player as before. A message says whose
  controller is gone or back; F1, Change keys, Gamepad buttons, Controllers lets the players swap.
- **The game pauses** by itself when the controller of player 1 goes away in a race.
- **Start without a usable graphics card:** on a computer whose graphics chip has neither Direct3D 12 nor Vulkan, such as the Intel HD
  Graphics 4400 of 2013, the game could crash before it began. It starts now and says over the picture what is missing.
  Without such a card it is too slow to play.
- **Mac:** the setup can now prepare the graphics card, so the first picture should come sooner. Not tested with the game on a Mac.
