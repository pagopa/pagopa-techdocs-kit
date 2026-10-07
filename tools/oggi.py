#!/usr/bin/env python3
"""Stampa la data di sistema in formato ISO (AAAA-MM-GG).

Le date nei nomi dei file e nei registri sono sempre la data di sistema, mai
dedotte: questo tool la fornisce allo stesso modo su ogni sistema operativo.

    python3 kit/tools/oggi.py
"""

import kitlib as k

if __name__ == "__main__":
    print(k.oggi())
