# -*- coding: utf-8 -*-
from rich.console import Console
import time

console = Console()

lyrics = """
Kannukkoru vannakilii
Kaadhukkoru gaanakkuyil
Nenjukkoru vanjikkodi needhaanamma  

Kannukkoru vannakilii
Kaadhukkoru gaanakkuyil
Nenjukkoru vanjikkodi needhaanamma  

Thathi thavalum thangha chimizhae
Ponghi perghum sangha tamizhae
Mutham thara nitham varum natchathiram
Yaarodu inghu ennaku enna pechu
Nee thaanae kannae naan vanghum moochu
Vazhnthaga vendum vaa vaa kannae

Raasaathi unna kaannadha nenju
Kaathaadi polaadudhu
Pozhudhaagi pochu
Velakethiyaachu
Ponmaanae onna theduthu
"""

# 🎯 Target total duration (in seconds)
target_duration = 45.0

# Calculate delay per character
total_chars = len(lyrics)
delay_per_char = target_duration / total_chars

console.rule("[bold red]🎧 Tamil Melody Mode 🎧")

start_time = time.time()
for char in lyrics:
    console.print(char, end="", style="bold bright_magenta")
    time.sleep(delay_per_char)

console.print("\n[bold red]💞[/bold red]")
console.rule("[bold red]🎵 End of Song 🎵")

end_time = time.time()
console.print(f"\n[green]✅ Finished in {end_time - start_time:.2f} seconds![/green]")
