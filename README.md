# Invisighoul 👻

## Demo
Demo Video: <https://youtu.be/g1XZR-GLNxc>

## GitHub Repository
GitHub Repo: <https://github.com/kadendang/PFDA_Final.git>

## Description
Invisighoul is a Pac-Man-inspired arcade game. The goal is to navigate through a maze, collect points, and avoid the ghost chasing the player. The ghost is invisible, so the player must approximate the ghost's location using visual and audio cues. When the ghost is closer, the EMF level and music volume increases. The game tracks the player's score and lives, and ends when the player runs out of lives. Players start/restart the game by pressing the spacebar and move with the arrow keys.

The game uses a tile-based board to create its maze. The board is stored as a grid of numbers in board.py, with each number representing a different type of tile, such as a wall, corner, or collectible. The main file handles the gameplay, including drawing the maze, moving the player, spawning collectibles, tracking the score, and controlling the enemy.

The enemy uses the player's position and direction to choose where to move. It targets four tiles ahead of where the player is facing, attempting to flank them. It checks which neighboring tiles are walkable and chooses a direction that brings it closer to its target. As the score increases, the ghost's speed increases. This gives the enemy the ability to pursue the player while navigating the maze. The project also includes an assets folder containing the game's sprites and music.

This project was made with the help of the following YouTube tutorials:
- <https://youtu.be/9H27CimgPsQ?si=xBGXtFvLqP1Z3AbI>
- <https://youtu.be/sUh49-iv_mc?si=FdLqYp-eEcjbGNeB>
