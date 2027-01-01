"""Writes race_9 to race_38: pop punk, emo, screamo, dance punk, garage rock, slow synth-bass hip-hop and indie pop, played by band.py, and robots, trance and techno, played by machines.py. Every tune, riff and beat is our own.
Name songs to render only those: make_songs.py race_11 race_20"""
import multiprocessing as mp, sys
import numpy as np
from band import Band
from dsp import SR, t_, bp
from machines import Machine

RING, EIGHTHS, MUTED = "X---------------", "X-X-X-X-X-X-X-X-", "m-m-m-m-m-m-m-m-"
V = lambda **k: dict(voice=True, **k)


# ---- pop punk
def tank():            # THE PARTS BIN: crunchy two-guitar rock, a lead that will not sit still, everything half a beat early
    s = Band("race_9", 158, 34, 57, "major", 901, levels=dict(lead=-4, sing=-8))
    riff = "10 - 9 8 - 5 6 8 | 11 - 10 8 - 6 8 - | 10 - 9 8 - 5 6 8 | 9 - 8 7 - 5 7 9"
    hook = "13 - 12 10 - 8 10 - | 12 - 10 - 8 - 7 8 | 9 - 11 12 - 11 9 - | 10 - 8 - 6 - 8 10 | 13 - 12 10 - 8 10 - | 12 - 15 - 12 - 10 8 | 9 - 11 - 12 - 11 9 | 9 - 7 - 5 - - -"
    push = ["X-----X---X-X---", "X-----X-X---X-X-"]
    s.part("1 4 1 5", gtr=push, shape="full", tone="crunch", bass="x-----x---x-5-x-", beat="rock", tunes=[(riff, dict(tone="riff"))])
    s.part("1 1 4 4 1 1 6 5", gtr=["m-m-m-X-m-m-X---", "m-m-m-m-m-X-X---"], bass="x-x-x-x-x-x-5-3-", beat="rock", tunes=[("r - - - 12 10 8 9 | r - - - r - - - | r - - - 11 10 8 6 | r - - - 8 - 9 -", dict(tone="twang"))])
    s.part("4 1 5 6 4 1 5 5", gtr=EIGHTHS, bass="x-x-x-x-x-x-x-5-", beat="big", tunes=[(hook, {}), (hook, V(up=-12, vowels="aoeaou"))])
    s.part("2 4 6 5", gtr="X-----X-----X---", bass="x-----x-----5---", beat=dict(k="x.....x.....x...", s="....x.......x...", h="o.......o......."), arp="0123456542310232", crash=2, tunes=[("6 - - - 4 - 6 - | 6 - - - 8 - - - | 8 - - - 10 - 8 - | 9 - - - - - - -", V(up=-12, vowels="ou", people=4))])
    s.part("1 4", gtr=push, shape="full", tone="crunch", bass="x-----x---x-5-x-", beat="rock", tunes=[(riff, dict(tone="riff", harm=2))])
    s.part("4 1 5 6 4 1 5 5", gtr=EIGHTHS, bass="x-x-5-x-o-x-5-3-", beat="crash", crash=2, tunes=[(hook, dict(harm=2)), (hook, V(up=-12, vowels="aoeaou", people=3))])
    s.write()


def grease():          # LATE FOR PRACTICE: three chords and a bass player who cannot stay on one note
    s = Band("race_10", 206, 44, 52, "major", 902, levels=dict(bass=-2, lead=-6, sing=-5))
    walk = ["x-x-2-3-5-5-6-5-", "x-x-3-5-6-5-3-2-", "o-o-6-5-3-3-2-3-", "x-3-5-6-o-6-5->-"]
    tune = "10 10 - 10 9 - 8 - | 9 9 - 11 - 9 - 7 | 8 8 - 8 10 - 8 - | 6 - 8 - 11 - 10 - | 10 10 - 10 12 - 10 - | 9 - 12 - 11 - 9 - | 11 - 10 - 8 - 6 8 | 8 - - - r - - -"
    s.part("1 5 4 5", gtr=["X---X---X-X-X-X-", EIGHTHS], beat="fast", bass=walk, tunes=[("8 - 10 12 - 10 12 13 | 9 - 11 12 - 11 9 7 | 8 - 10 11 - 13 11 10 | 9 - 11 12 - 14 12 11", {})])
    s.part("1 5 6 4 1 5 4 5", gtr=[MUTED, "m-m-m-m-X---X---"], ggain=.8, beat="skate", bass=walk, tunes=[("5 5 - 5 3 - 5 - | 5 - 7 - 5 - r - | 6 6 - 6 5 - 3 - | 4 - 6 - 8 - r - | 5 5 - 5 3 - 5 - | 5 - 7 - 9 - r - | 6 6 - 6 8 - 6 - | 5 - 7 - 9 - r -", V(vowels="eaoia"))])
    s.part("1 5 6 4 1 5 4 1", gtr=EIGHTHS, beat="fast", bass=["x-x-x-x-5-5-3-2-"], tunes=[(tune, V(vowels="aoaie", people=2)), (tune, V(harm=2, vowels="aoaie", people=2, gain=.6))])
    s.part("6 6 4 4", gtr=["X---....X---....", "X---X---X---X---"], beat=dict(k="x.......x.......", s="....x.......x...", h="o.......o......."), bass=walk, tunes=[("3 - - 3 - - 5 - | 3 - - - - - r - | 4 - - 4 - - 6 - | 8 - - - 7 - 6 -", V(vowels="oa", people=5, gain=1.2))])
    s.part("1 5 4 4", beat=dict(k="x...x...x...x...", h="x.x.x.x.x.x.x.x."), bass=["o-o-x-x-3-3-5-5-", "o-o-6-6-5-5-3-3-", "x-x-3-3-5-5-6-6-", "o-6-5-3-2-3-5->-"], crash=0)
    s.part("1 5 6 4 1 5 4 5", gtr=[MUTED, "m-m-m-m-X---X---"], ggain=.85, beat="skate", bass=walk, tunes=[("10 - 8 - 5 - 6 8 | 9 - 7 - 5 - 7 9", dict(bars=(4, 8)))])
    s.part("1 5 6 4 1 5 4 1", gtr=EIGHTHS, beat="fast", bass=walk, crash=2, tunes=[(tune, V(vowels="aoaie", people=3)), (tune, V(harm=2, vowels="aoaie", people=3, gain=.7)), ("15 - - - 12 - - - | 14 - - - 12 - - - | 13 - - - 15 - - - | 13 - - - 11 - 13 -", {})])
    s.write()


def rites():           # THE PALLBEARINGS: minor key, one guitar, a bass out front, somebody buried under the bike shop
    s = Band("race_11", 156, 34, 52, "minor", 903, levels=dict(bass=-1, lead=-6, sing=-5), kit=dict(snare=178, ring=17))
    hook = "10 - - 8 - 6 8 - | 10 - 9 - 7 - 5 - | 9 - 9 11 - 9 7 - | 8 - - - 7 - 8 - | 10 - - 8 - 6 8 10 | 12 - 10 9 - 7 9 - | 11 - 9 - 7 - 9 - | 9 - - - - - - -"
    s.part("1 1 6 7", beat=[dict(h="x...x...x...x..."), dict(k="x...x...x...x...", h="x...x...x...x...")], bass=["o---5-3-x---3-5-", "o---5-3-x-2-3-5-", "o---5-3-x---3-5-", "o---5-3-2---5-3-"], crash=0, grit=2.6)
    s.part("1 1 6 7", gtr=RING, beat="rock2", bass=["o---5-3-x---3-5-", "o---5-3-x-2-3-5-", "o---5-3-x---3-5-", "o---5-3-2---5-3-"], grit=2.6, tunes=[("8 - 8 9 - 10 9 - | 8 - 7 - 5 - - - | 6 - 8 - 10 - 8 - | 9 - 7 - 11 - 9 -", dict(tone="twang", gain=1.1))])
    s.part("1 1 3 7 1 1 6 7", gtr=MUTED, gpan=None, beat="rock", bass="x-x-x-x-x-x-x-x-", grit=2.6, tunes=[("5 - 5 5 - 3 5 - | 8 - 7 - 5 - r - | 7 - 7 7 - 5 7 - | 9 - 7 - 4 - r -", V(vowels="eaoiau", people=1))])
    s.part("6 3 7 1 6 3 7 7", gtr=["X-X-X-X-X-X-X-X-", "X-X-X-X-X---X-X-"], beat="crash", bass="x-x-x-x-5-5-3-2-", grit=2.6, crash=2, tunes=[(hook, V(vowels="aoeau")), (hook, V(vowels="aoeau", harm=2, gain=.6))])
    s.part("4 4 1 5", gtr=["X-------X-----X-", "X-----X---X-----"], beat="half", bass=["o---5-3-x---3-5-"], grit=2.6, tunes=[("8 - - - 6 - - - | 4 - - - 6 - - - | 5 - - - 3 - - - | 5 - - - 7 - - -", V(vowels="uo", people=5))])
    s.part("6 3 7 1 6 7", gtr=EIGHTHS, beat="big", bass="x-x-5-x-o-x-5-3-", grit=2.6, crash=2, tunes=[(hook, V(vowels="aoeau", people=3)), ("13 - 12 - 10 - 8 - | 12 - 14 - 12 - 10 - | 11 - 13 - 14 - 13 - | 12 - 10 - 8 - 10 -", {})])
    s.write()


# ---- emo
def headwind():        # MESA AVENUE: starts with one guitar in an empty room and keeps adding things until it cannot
    s = Band("race_12", 140, 30, 50, "major", 904, low=38, room=.2, levels=dict(arp=-4, lead=-6, sing=-6, gtr=0), kit=dict(kick=56, snare=172, ring=15))
    bells = "12 - - - 10 - - - | 12 - - - 9 - - - | 11 - - - 13 - - - | 11 - - - 10 - 8 -"; hook = "10 - - 9 - 8 - 5 | 8 - - 10 - 12 - - | 9 - - 11 - 9 - 7 | 8 - - - 10 - 8 - | 13 - - 12 - 10 - 8 | 10 - - 12 - 15 - - | 14 - - 12 - 11 - 9 | 9 - - - - - - -"
    s.part("1 6 4 4", arp=["0.2.3.4.3.2.4.2.", "0.2.3.5.3.2.5.2."], crash=0, fill=False, tunes=[(bells, dict(tone="bell", gain=.7, bars=(2, 4)))])
    s.part("1 6 4 4 1 6 4 5", arp=["0.2.3.4.3.2.4.2.", "0.2.3.5.3.2.5.2."], beat="toms", bass="x---x---x---x-5-", crash=8, tunes=[(bells, dict(tone="bell", gain=.7)), ("5 - - - 3 - - - | 3 - - - 1 - 3 - | 4 - - - 6 - 5 - | 6 - 5 - 4 - 2 -", V(vowels="uoa", people=1, up=12))])
    s.part("4 1 5 6 4 1 5 5", gtr=["X-----X-X---X-X-", "X-X-X-X-X-X-X-X-"], shape="add9", bass="x-x-x-x-x-x-x-5-", beat="big", tunes=[(hook, {}), (hook, V(up=0, vowels="aoeo"))])
    s.part("6 4", gtr=RING, shape="add9", arp="0123456543210123", bass="x-------5-------", beat=["none", dict(k="x...x...x...x...", s="g.g.g.g.xxxxxxxx")], fill=False)
    s.part("4 1 5 6 4 1 5 5", gtr="X-X-X-X-X-X-X-X-", shape="add9", gtr2=("X-X-X-X-X-X-X-X-", dict(shape="oct", gain=.5, pan=0)), bass="x-5-x-5-o-5-x-5-", beat="crash", crash=2, tunes=[(hook, dict(harm=2, gain=.9)), (hook, V(vowels="aoeo", people=4)), ("6 - - - 4 - - - | 5 - - - 3 - - - | 5 - - - 7 - - - | 6 - - - 8 - - - | 6 - - - 4 - - - | 5 - - - 3 - - - | 5 - - - 7 - - - | 5 - - - 7 - 9 -", V(vowels="ou", people=3, gain=.7))])
    s.write(rms=-13.4)


def kisses():          # MILWAUKEE MITTENS: bright, bouncing, not a worry in it
    s = Band("race_13", 164, 35, 55, "major", 905, levels=dict(lead=-3, sing=-5, arp=-5), kit=dict(snare=214, ring=24), room=.1)
    bop = "X-X-..X-X-..X-X-"; riff = "8 8 - 10 - 8 5 - | 6 6 - 8 - 6 4 - | 8 8 - 10 - 12 10 - | 9 - 11 - 9 - 7 -"
    hook = "12 - 10 8 - 10 12 - | 13 - 11 - 8 - r - | 12 - 10 8 - 10 9 - | 9 - 7 - 5 - 7 - | 12 - 10 8 - 10 12 - | 13 - 15 - 13 - 11 - | 9 - 11 - 12 - 11 9 | 8 - - - r - - -"
    s.part("1 4 1 5", gtr=bop, shape="full", tone="crunch", bass="x-x-5-5-x-x-3-2-", beat=dict(k="x.....x.x.x.....", s="....x.......x...", h="x.x.x.x.x.x.x.x.", j="..x...x...x...x."), tunes=[(riff, dict(tone="twang"))])
    s.part("1 1 4 4 1 1 5 5", gtr="x---x-x-x---x-x-", shape="top", tone="edge", ggain=.8, arp="..2...3...5...3.", bass=["x---5---x---5-3-", "x---5---o-6-5-3-"], beat="stomp", tunes=[("3 3 - 3 5 - 3 - | 1 - 3 - 5 - r - | 6 6 - 6 8 - 6 - | 4 - 6 - 8 - r - | 3 3 - 3 5 - 3 - | 5 - 6 - 8 - r - | 7 7 - 7 9 - 7 - | 5 - 7 - 9 - r -", V(vowels="aeoai", people=1))])
    s.part("1 4 1 5 1 4 5 1", gtr=EIGHTHS, shape="full", tone="crunch", bass="x-x-x-5-o-5-3-2-", beat=dict(k="x.....x.x.x.....", s="....x.......x...", h="o...o...o...o...", j="x.x.x.x.x.x.x.x."), tunes=[(hook, V(up=-12, vowels="aaoea", people=3)), (hook, dict(tone="twang", gain=.9))])
    s.part("6 4 5", gtr="X---X---X-------", shape="full", tone="crunch", bass="x---x---5-------", beat=dict(k="x...x...x.......", s="x...x...x.......", p="..........x.x.x."), crash=1, fill=False, tunes=[("10 - 8 - 6 - - - | 11 - 10 - 8 - - - | 9 - 11 - 12 - 14 -", dict(tone="synth", gain=.7))])
    s.part("1 4 1 5", gtr=bop, shape="full", tone="crunch", bass="x-x-5-5-x-x-3-2-", beat="stomp", tunes=[(riff, dict(tone="twang", harm=2))])
    s.part("1 4 1 5 1 4 5 1", gtr=EIGHTHS, shape="full", gtr2=("X-X-X-X-X-X-X-X-", dict(gain=.5)), tone="crunch", bass="x-x-x-5-o-5-3-2-", beat=dict(k="x...x...x...x...", s="....x.......x...", h="o...o...o...o...", j="x.x.x.x.x.x.x.x."), crash=2, tunes=[(hook, V(up=-12, vowels="aaoea", people=4)), (riff + " | 8 8 - 10 - 8 5 - | 6 6 - 8 - 6 4 - | 9 9 - 11 - 9 7 - | 8 8 - 10 - 8 5 -", {}), (hook, V(up=-12, harm=2, vowels="aaoea", gain=.6))])
    s.write()


def pennies():         # PRETTY STITCHES: sweet as anything until somebody opens the wrong door
    s = Band("race_14", 152, 32, 50, "minor", 906, low=38, levels=dict(scream=-4, sing=-4, keys=-7, lead=-7), kit=dict(kick=54, snare=182, ring=16), room=.15)
    hook = "10 - - 12 - 10 8 - | 9 - - 10 - 9 7 - | 7 - 9 - 11 - 9 - | 8 - - - 6 - 8 - | 10 - - 12 - 13 12 - | 9 - 10 - 12 - 14 - | 11 - 9 - 7 - 9 - | 11 - - - 9 - - -"
    chug = ["m-mmX---m-mmX-m-", "m-mmX---X-X-X---"]
    s.part("1 6 3 7", keys="x.x.x.x.x.x.x.x.", ktone="piano", kgain=.9, arp="0...3...2...5...", fill=False, crash=0, beat=["none", "none", "tick", "tick"], tunes=[("5 - - 3 - - 5 - | 6 - - 5 - - 3 - | 5 - - 7 - - 5 - | 4 - - - 2 - - -", V(up=12, vowels="ueo", people=1))])
    s.part("1 1 6 5", gtr=chug, bass=["x-xxx---x-xxx-x-", "x-xxx---x-x-x---"], beat="crash", crash=2, tunes=[("8 - - - 10 - 8 - | r - 8 8 - - - - | 10 - - - 8 - - - | 9 - 9 - 9 - - -", dict(scream=True, vowels="aea")), ("15 14 12 - 15 14 12 - | 15 14 10 - 12 - 14 -", dict(tone="riff", gain=.8))])
    s.part("6 7 1 1 6 7 1 5", gtr=["m-m-m-m-m-m-X---", "m-m-m-m-X---X---"], ggain=.75, bass="x-x-x-x-x-x-x->-", beat="rock2", arp="3.5.6.5.3.5.6.5.", again=.8, tunes=[("6 - 8 - 6 - 5 - | 7 - 9 - 7 - r - | 8 - 7 - 5 - 3 - | 5 - - - r - - - ", V(vowels="aeoiu", people=1, up=0, gain=1.0))])
    s.part("6 3 7 4 6 3 7 7", gtr=EIGHTHS, shape="full", bass="x-x-x-x-x-x-x-5-", beat="big", tunes=[(hook, V(vowels="aoea", people=2)), (hook, V(vowels="aoea", harm=2, gain=.65)), (hook, dict(gain=.8))])
    s.part("1 1 6 5", gtr=["m--m--m--m--m-X-", "m--m--m--m--X-X-"], bass=["x--x--x--x--x-x-"], beat="chug", crash=0, ggain=1.15, tunes=[("8 - - 8 - - - - | r - 10 - 8 - - - | 8 - - 8 - - - - | 9 - - - - - - -", dict(scream=True, people=3, vowels="aao")), ("9b - 8 - r - - - | r - - - 9b - 8 -", dict(tone="riff", up=12, gain=.6))])
    s.part("6 3 7 4", gtr=EIGHTHS, shape="full", bass="x-x-x-x-x-x-x-5-", beat="crash", crash=2, tunes=[(hook, V(vowels="aoea", people=3)), ("8 - - - - - - - | 10 - - - 9 - - - | 9 - - - - - - - | 8 - - - 11 - - -", dict(scream=True, gain=.8)), ("13 - 12 - 10 - 12 - | 12 - 14 - 12 - 10 - | 14 - 13 - 11 - 13 - | 13 - 11 - 10 - 8 -", {})])
    s.write()


def crash_():          # GENTLY USED: a slow dance in six, a grudge, and then all of it at once
    s = Band("race_15", 112, 24, 52, "minor", 907, room=.18, levels=dict(arp=-3, sing=-4, scream=-8, lead=-6), kit=dict(kick=55, snare=176, ring=14))
    hook = "10 - - 8 - 6 8 - - 10 - - | 12 - - 10 - 9 7 - - - - - | 8 - - 10 - 8 5 - - 7 - - | 9 - - 7 - 9 11 - - 9 - -"
    s.part("1 6 3 7", arp=["0.232.0.232.", "0.232.5.323."], bass=["x-----------", "x-----5-----"], beat=["none", "none", dict(h="r..r..r..r.."), dict(h="r..r..r..r..")], crash=0, fill=False)
    s.part("1 6 3 7", arp=["0.232.0.232."], bass=["x--x--5--3--", "x--x--5--2--"], beat="sway", crash=0, fill=False, tunes=[("5 - - 5 - 3 5 - - 3 - - | 6 - - 5 - 3 1 - - - r - | 5 - - 5 - 7 5 - - 3 - - | 4 - - 2 - 4 7 - - r - -", V(up=0, vowels="eaou", people=1))])
    s.part("4 6 1 5", gtr=["m.mm.mm.mm.m", "m.mm.mX--X--"], ggain=.7, bass=["x-xx-xx-xx-x"], beat="sway", tunes=[("8 - - 8 - 6 8 - - 9 - - | 10 - - 8 - 6 8 - - r - - | 10 - - 10 - 8 10 - - 12 - - | 9 - - 11 - 12 14 - - - - -", V(up=0, vowels="eaou", people=2))])
    s.part("6 3 1 7", gtr=["X--X--X--X--", "X--X-XX--X--"], shape="full", bass="x-xx-xx-x5-3", beat="sway2", crash=1, tunes=[(hook, V(vowels="aoau", people=3)), (hook, dict(gain=.8))])
    s.part("1 1", arp="0.232.0.232.", bass="x-----------", crash=0, beat=["none", dict(s="g.gg.gg.xxxx", k="x..x..x..x..")], fill=False, tunes=[("r - - r - - 5 - 5 5 - 3 | 5 - - - - - r - - - - -", V(vowels="ou", people=1, up=0))])
    s.part("6 3 1 7 6 7", gtr=["X-XX-XX-XX-X", "X--X-XX--X--"], shape="full", gtr2=("X--X--X--X--", dict(shape="oct", gain=.5, pan=0)), bass="x-xx-xx-xx-x", beat="sway2", crash=1, tunes=[(hook, V(vowels="aoau", people=4)), (hook, V(vowels="aoau", harm=2, gain=.7)), ("8 - - - - - 10 - - - - - | 9 - - - - - 7 - - - - - | 8 - - - - - 12 - - - - - | 11 - - - - - 9 - - - - -", dict(scream=True)), (hook, dict(up=12, gain=.6))])
    s.write()


# ---- heavier
def avalanche():       # TWICE REMOVED: tuned down, two guitars chasing each other a third apart, then the floor goes
    s = Band("race_16", 196, 42, 50, "minor", 908, low=38, levels=dict(lead=-2, scream=-5, bass=-3, sing=-5), kit=dict(kick=52, snare=204, ring=22), room=.09)
    run = "8 1m 10 1m 9 1m 8 7 | 8 1m 12 1m 10 1m 9 7 | 6 1m 8 1m 10 1m 8 6 | 7 5 7 9 11 9 7 5"; run2 = "8 9 10 12 10 9 8 5 | 6 8 10 13 12 10 8 6 | 7 9 11 14 12 11 9 7 | 9 7 9 11 12 11 9 7"
    hook = "12 - - - 10 - 8 - | 10 - 9 - 7 - - - | 9 - - - 11 - 12 - | 8 - - - - - 7 - | 13 - - - 12 - 10 - | 12 - 10 - 9 - - - | 11 - - - 9 - 7 - | 9 - - - - - - -"
    s.part("1 1 6 7 1 1 6 5", gtr=["m-m-m-m-m-m-m-m-", "m-mmm-mmX---X---"], bass="x-xxx-xxx-xxx-x-", beat=["dbeat", "dbeat", "dbeat", "fast"], tunes=[(run, dict(tone="riff", harm=2, echo=0))])
    s.part("1 6 7 5 1 6 7 5", gtr=["m-mmm-mmm-mmX---", "m-mmm-mmX---X---"], bass="x-xxx-xxx-xxx-x-", beat="fast", tunes=[("8 - 8 - 10 - 8 - | 8 - 6 - - - r - | 9 - 9 - 11 - 9 - | 9 - 7 - - - r - ", dict(scream=True, people=2, vowels="aeoa")), (run2, dict(tone="riff", echo=0, bars=(4, 8), gain=.7))])
    s.part("6 3 7 1 6 3 7 5", gtr=EIGHTHS, shape="full", bass="x-x-x-x-x-x-5-3-", beat="crash", crash=2, tunes=[(hook, V(vowels="aoeo", people=3)), (hook, dict(gain=.55))])
    s.part("1 1 6 5", beat="none", crash=1, fill=True, gtr="X-------........", bass="x-------........", tunes=[(run2, dict(tone="riff", harm=2, echo=0))])
    s.part("1 1 1 2b 1 1 6 5", gtr=["m-.m-.m-.m-.m-m-", "m-.m-.X---..m-m-"], bass=["x-.x-.x-.x-.x-x-", "x-.x-.x---..x-x-"], ggain=1.2, beat=dict(k="x..x..x..x..x.x.", s="........x.......", h="c...r...c...r..."), crash=4, tunes=[("8 - - - - - - - | r - - - 10 - - - | 8 - - - - - - - | 9b - - - - - - - | 8 - - - - - - - | r - - - 10 - - - | 8 - - - 10 - - - | 9 - - - - - - -", dict(scream=True, people=3, vowels="aoa")), ("15 - 14 - 12 - 10 - | 15 - 14 - 17 - 16b - | 13 - 12 - 10 - 8 - | 14 - 12 - 9 - 11 -", dict(gain=.6, bars=(4, 8)))])
    s.part("6 3 7 1 6 7", gtr=EIGHTHS, shape="full", bass="x-x-x-x-o-o-5-3-", beat="dbeat", crash=2, tunes=[(hook, V(vowels="aoeo", people=4)), ("8 - - - - - - - | 10 - - - 9 - - - | 9 - - - - - - - | 8 - - - 10 - - - | 8 - - - 10 - - - | 9 - - - - - - -", dict(scream=True, gain=.8)), (run2, dict(tone="riff", echo=0, gain=.6))])
    s.write()


def flights():         # WEDNESDAY VIGIL: octaves shaking apart over the drums, one voice singing, another one not
    s = Band("race_17", 166, 36, 52, "minor", 909, levels=dict(arp=-3, scream=-5, sing=-5, lead=-3), kit=dict(kick=56, snare=188, ring=17), room=.17)
    shake = lambda *bars: " | ".join(" ".join(f"{a}" for a in b for _ in range(4)) for b in bars); trem = shake((10, 12, 10, 8), (10, 12, 13, 12), (12, 10, 9, 7), (9, 11, 9, 7))
    hook = "10 - 10 - 12 - 10 - | 10 - 8 - 6 - 8 - | 7 - 9 - 12 - 10 - | 11 - 9 - 7 - - - | 10 - 10 - 12 - 13 - | 12 - 10 - 8 - 10 - | 11 - 12 - 14 - 12 - | 9 - - - - - - -"
    s.part("1 6 3 7", arp=["0.3.4.3.5.3.4.3."], atone="crunch", beat="toms", crash=0, bass="x---------------", fill=True)
    s.part("1 6 3 7", gtr="X-------X-------", shape="add9", beat="big", bass="x-x-x-x-x-x-x-x-", crash=2, tunes=[(trem, dict(tone="octave", echo=.12))])
    s.part("1 1 6 6 3 3 7 7", gtr=["m-m-m-m-m-m-m-m-", "m-m-m-m-m-X-----"], ggain=.7, arp="0.3.4.3.5.3.4.3.", beat="roll", bass="x-x-x-x-x-x-5-3-", tunes=[("5 - - 5 - 6 5 - | r - 5 - 8 - 7 - | 6 - - 6 - 8 6 - | r - 6 - 5 - 3 - | 5 - - 5 - 7 5 - | r - 7 - 8 - 10 - | 9 - - 9 - 7 9 - | r - 9 - 11 - - -", V(vowels="eoau", people=1))])
    s.part("1 6 3 7 1 6 3 5", gtr=EIGHTHS, shape="5", bass="x-x-x-x-x-x-x-5-", beat="crash", crash=2, tunes=[(hook, V(vowels="aeoa", people=2)), ("r - - - 8 - - - | 8 - - - - - r - | r - - - 7 - - - | 9 - 9 - 9 - - -", dict(scream=True, vowels="aeo")), (trem, dict(gain=.5, echo=0))])
    s.part("6 6 4 4", gtr="X---------------", shape="add9", arp="0123212301232123", beat=dict(k="x.....x.........", s="........x.......", t="..............33", h="r...r...r...r..."), bass="x-------5---x---", crash=2, tunes=[("8 - - - 6 - - - | 5 - - - 3 - - - | 4 - - - 6 - - - | 8 - - - - - - -", V(vowels="uoa", people=3))])
    s.part("1 6 3 7 1 6 3 7", gtr="X-X-X-X-X-X-X-X-", shape="add9", bass="x-x-x-x-o-o-5-3-", beat=["dbeat", "crash"], crash=2, tunes=[(hook, V(vowels="aeoa", people=3)), ("8 - - - - - - - | 8 - - - 10 - - - | 7 - - - - - - - | 9 - - - 11 - - - | 10 - - - 8 - - - | 8 - - - - - - - | 10 - - - 12 - - - | 11 - - - - - - -", dict(scream=True)), (trem, dict(gain=.7, echo=.1))])
    s.write()


# ---- dance punk
def dock():            # FIBBERS: one bass line, one broken guitar, a cowbell, and a man with a megaphone
    s = Band("race_18", 134, 28, 52, "phrygian", 910, levels=dict(bass=2, gtr=-5, drums=2, scream=-6, noise=-7, lead=-7), kit=dict(kick=58, snare=230, ring=30, dead=True), room=.07)
    fat = ["x-x-..x-..o-x-..", "x-x-..x-..2-..3-"]; bare = dict(k="x...x...x...x...", s="....x.......x...", h="x.x.x.x.x.x.x.x."); full = dict(k="x..xx...x.x.x...", s="....x..g....x..g", h="xxoxxxoxxxoxxxox", b="x..x..x...x.x...")
    scrape = ["..x.......x..xx.", "..x...x.......x.", "..x.......x..xx.", "x-x-x-x-xxxxxxxx"]; shout = dict(scream=True, people=2, vowels="aoe", up=0)
    s.part("1 1 1 1", bass=fat, grit=7, beat=[dict(k="x...x...x...x..."), dict(k="x...x...x...x..."), bare, bare], crash=0, fill=False)
    s.part("1 1 1 1", bass=fat, grit=7, beat=full, gtr=scrape, shape="rub", tone="edge", gpan=.7, crash=0, fill=False)
    s.part("1 1 1 1 1 1 1 1", bass=fat, grit=7, beat=full, gtr=scrape, shape="rub", tone="edge", gpan=.7, crash=0, tunes=[("8 8 - 8 r - r - | r - - - r - - - | 8 8 - 8 r - 10 - | 9 - 8 - r - - -", shout)])
    s.part("2 2 1 1", bass="x-x-x-x-x-x-x-x-", grit=9, gtr=["X-X-X-X-X-X-X-X-"], shape="rub", tone="fuzz", gpan=None, beat=dict(k="x...x...x...x...", s="x...x...x...x...", h="c...o...c...o..."), crash=2, tunes=[("9 - - - - - - - | 9 - - - 11 - - - | 8 - - - - - - - | 8 - 8 - 8 - 8 -", dict(shout, people=4))])
    s.part("1 1", beat=dict(b="x..x..x...x.x...", p="....x.......x...", k="x...x...x...x..."), crash=0, fill=False, tunes=[("8 8 - 8 r - r - | r - 8 8 - 8 r -", shout)])
    s.part("1 1 1 1 2 2", bass=fat, grit=9, beat=dict(full, p="....x.......x..."), gtr=scrape, shape="rub", tone="fuzz", gpan=.6, gtr2=("..c...c...c...cc", dict(shape="5", pan=-.6, gain=1.4)), crash=2, tunes=[("8 8 - 8 r - r - | r - 10 10 - 8 r - | 8 8 - 8 r - 10 - | 9 - 8 - r - - - | 9 9 - 9 r - 11 - | 9 - - - - - - -", dict(shout, people=4)), ("15 - 16 - 15 - 16 - | 15 - 16 - 18 - 16 -", dict(tone="synth", gain=.8, echo=0, bars=(2, 6)))])
    s.write()


def velodrome():       # THE ARCHDUKES: sharp suits, sharper guitars, everybody on the same riff
    s = Band("race_19", 138, 30, 59, "dorian", 911, levels=dict(bass=-1, gtr=-2, lead=-3, sing=-5), kit=dict(kick=60, snare=206, ring=26, dead=True), room=.08)
    riff = "1 - r 1 3 - 4 3 | r 1 - 3 1 - 0 - | 1 - r 1 3 - 4 5 | r 7 - 5 4 - 3 -"; stab = ["..x...x...x..xx.", "..x...x...x...x."]
    hook = "8 - 8 - 7 - 5 - | 7 - 7 - 6 - 4 - | 6 - 6 - 8 - 10 - | 9 - - - 7 - r - | 8 - 8 - 10 - 12 - | 11 - 11 - 9 - 7 - | 10 - 8 - 6 - 8 - | 9 - - - - - - -"
    s.part("1 1 1 1", beat=["stomp", "stomp", "disco", "disco"], crash=0, tunes=[(riff, dict(tone="twang", up=0, echo=0, pan=0)), (riff, dict(tone="riff", up=-12, echo=0, gain=.7, bars=(2, 4)))])
    s.part("1 1 4 4 1 1 5 5", gtr=stab, shape="top", tone="edge", gpan=.6, gtr2=("m-m-m-m-m-m-m-m-", dict(tone="crunch", pan=-.6, gain=.6)), bass=["x-o-x-o-x-o-5-o-", "x-o-x-o-3-3-5-5-"], beat="disco", tunes=[("5 - 5 5 - 4 3 - | r - 3 4 - 5 r - | 6 - 6 6 - 8 6 - | r - 6 4 - 6 r - | 5 - 5 5 - 7 8 - | r - 8 7 - 5 r - | 9 - 9 9 - 7 9 - | r - 9 - 7 - 5 -", V(up=0, vowels="eoaie", people=1))])
    s.part("1 7 4 5 1 7 4 5", gtr="X-X-X-X-X-X-X-X-", shape="full", tone="crunch", bass="x-o-x-o-x-o-x-o-", beat=dict(k="x...x...x...x...", s="....x.......x...", h="..o...o...o...o.", p="....x.......x..."), crash=2, tunes=[(hook, V(up=-12, vowels="aeoa", people=4)), (hook, dict(tone="twang", gain=.6))])
    s.part("1 1", beat=["stomp", "disco"], bass="x-x-3-3-x-x-5-3-", crash=0, tunes=[(riff, dict(tone="riff", up=0, echo=0, harm=2))])
    s.part("1 7 4 5 1 7 4 5", gtr="X-X-X-X-X-X-X-X-", shape="full", gtr2=(stab[0], dict(shape="top", tone="edge", pan=0, gain=.8)), tone="crunch", bass="x-o-x-o-x-o-x-o-", beat=dict(k="x...x...x...x...", s="....x.......x...", h="x.oxx.oxx.oxx.ox", p="....x.......x..."), crash=2, tunes=[(hook, V(up=-12, vowels="aeoa", people=5)), (hook, V(up=-12, harm=2, vowels="aeoa", people=2, gain=.6)), ("15 - 14 - 12 - 14 - | 14 - 13 - 11 - 13 - | 13 - 12 - 10 - 8 - | 12 - 11 - 9 - 7 -", dict(gain=.7))])
    s.write()


def elevator():        # WARM WARM WEATHER: a cheap organ in a hurry, a beat that hiccups, a singer out of breath
    s = Band("race_20", 160, 34, 53, "major", 912, levels=dict(keys=-1, gtr=-4, bass=-1, lead=-3, sing=-4), kit=dict(kick=62, snare=222, ring=27, dead=True), room=.08)
    hop = ["x..x..x...x.x...", "x..x..x..x..x.x."]; riff = "12 r 12 10 r 8 10 - | 13 r 13 11 r 8 11 - | 12 r 12 10 r 8 6 - | 9 - 11 9 - 7 5 -"
    hook = "8 - 10 - 12 - 10 8 | 11 - 10 - 8 - 6 - | 9 - 9 11 - 9 7 - | 10 - 8 - 5 - r - | 8 - 10 - 12 - 13 12 | 13 - 11 - 8 - 11 - | 12 - 11 - 9 - 7 - | 8 - - - r - - -"
    s.part("1 4 1 5", keys=hop, bass=["x..x..x...5.o...", "x..x..x..5..3.2."], beat="jerk", crash=4, tunes=[(riff, dict(tone="synth"))])
    s.part("1 1 6 6 4 4 5 5", keys="..x...x...x...x.", kgain=.9, gtr=["x.....x.....x...", "x..x..x.....x.x."], shape="top", tone="edge", gpan=.6, bass=["x-..x-5-..5-x-..", "x-..x-5-o-5-3-2-"], beat="jerk", tunes=[("5 5 - 5 3 5 - r | 8 - 7 5 - 3 r - | 6 6 - 6 5 3 - r | 8 - 6 5 - 3 r - | 6 6 - 6 8 6 - r | 8 - 10 8 - 6 r - | 7 7 - 7 9 7 - r | 9 - 11 9 - 7 r -", V(vowels="aeiao", people=1))])
    s.part("1 4 5 1 1 4 5 1", keys="X-X-X-X-X-X-X-X-", kgain=.8, gtr="X-X-X-X-X-X-X-X-", shape="full", tone="crunch", bass="x-x-5-5-o-o-5-3-", beat=dict(k="x...x...x...x...", s="....x.......x...", h="..o...o...o...o.", j="x.x.x.x.x.x.x.x."), tunes=[(hook, V(vowels="aeoa", people=3)), ("15 - - - 12 - - - | 13 - - - 11 - - - | 14 - - - 12 - - - | 12 - - - 10 - - -", dict(tone="synth", gain=.7))])
    s.part("6 5 4 5", keys=["x...x...x.x.x...", "x...x...x......."], gtr=["x...x...x.x.x...", "x...x...x......."], shape="5", bass=["x...x...x.x.x...", "x...x...x......."], beat=[dict(k="x...x...x.x.x...", s="x...x...x.x.x..."), dict(k="x...x...x.......", s="x...x...x.......", p="..........x.x.x.")], crash=1, fill=False)
    s.part("1 4", beat=dict(k="x...x...x...x...", p="....x.......x..."), bass=["x-x-5-5-o-o-5-3-", "x-x-5-5-o-6-5->-"], keys="..x...x...x...x.", crash=0, tunes=[(riff, dict(tone="synth"))])
    s.part("1 4 5 1 1 4 5 1", keys="X-X-X-X-X-X-X-X-", kgain=.9, gtr="X-X-X-X-X-X-X-X-", shape="full", tone="crunch", bass="x-x-5-5-o-o-5-3-", beat=dict(k="x..x..x.x..x..x.", s="....x.......x...", h="c...o...c...o...", j="x.x.x.x.x.x.x.x."), crash=2, tunes=[(hook, V(vowels="aeoa", people=4)), (hook, V(harm=2, vowels="aeoa", people=2, gain=.6)), ("12 r 12 10 r 8 10 - | 13 r 13 11 r 8 11 - | 12 r 12 11 r 9 7 - | 12 r 12 10 r 8 5 -", dict(tone="synth", gain=.9))])
    s.write()


# ---- eight more, each with a sound the others do not have, and one tune at a time
def sparekey():        # MISSES THE BUS: a guitar that jangles, one that chugs, a bass that wanders off, a singer with something in his throat and friends who shout the end of the line
    s = Band("race_21", 140, 30, 57, "major", 931, levels=dict(gtr=0, bass=-2, drums=2, lead=-4, sing=-1, scream=-6), kit=dict(kick=58, snare=196, ring=20), room=.09)
    jangle = ["X--X--X-X-X-X---", "X--X--X-X---X-X-"]; roam = ["x-x-x-x-x-x-5-3-", "x-x-5-x-3-x-3-2-", "x-x-x-x-6-x-5-3-", "x-x-5-6-5-x-3-2-"]; chug = ("m-m-m-m-X-m-m-m-", dict(shape="5", tone="high", pan=.6, gain=.8))
    push = dict(k="x..x..x.x..x..x.", s="....x.......x...", h="o...o...o...o...")
    verse = "r 8 8 10 - 8 8 - | 10 - 9 8 - 6 - - | r 6 6 8 - 8 9 - | 8 - - 6 - r - - | r 8 8 10 - 8 10 - | 12 - 10 8 - 6 - - | r 9 9 11 - 9 9 - | 9 - - 7 - - r -"
    hook = "13 - 11 - 13 12 - 11 | 12 - - 9 - r - - | 10 - 8 - 10 11 - 10 | 8 - - - r - 6 8 | 11 - 9 - 11 12 - 11 | 9 - 12 - 14 - r - | 13 - 13 - 13 12 - 11 | 12 - - - 14 - - -"; gang = "r - - - r - - - | r - - - r - 9 9 | r - - - r - - - | r - - - 8 - r - | r - - - r - - - | r - - - r - 9 9 | r - - - r - - - | r - - - r - - -"
    s.part("6 4 6 4", gtr=["X-mmX-mmX-mmX-X-", "X-mmX-mmX-X-mmmm"], bass=["................", "................"] + roam[:2], beat=["none", "none", "rock2", "rock2"], crash=2, tunes=[("10 12 - 10 8 - 9 10 | 11 - 10 8 - 6 8 - | 10 12 - 10 15 - 12 10 | 11 - 13 11 - 10 8 -", dict(bars=(2, 4), echo=.08))])
    s.part("6 6 4 4 6 6 2 5", gtr=jangle, shape="full", tone="crunch", gpan=-.6, gtr2=chug, bass=roam, beat=["rock", "rock2"], crash=4, tunes=[(verse, V(up=-12, vowels="aeoiea", people=1, grit=3.5))])
    s.part("4 5 6 4 2 5", gtr="X-X-X-X-X-X-X-X-", bass="x-x-x-x-5-5-3-2-", beat=push, crash=2, tunes=[(hook, V(up=-12, vowels="aoeia", people=2, grit=3.5)), (gang, dict(scream=True, people=4, vowels="e"))])
    s.part("6 5 4 5", gtr=["m-m-m-m-m-m-X-X-", "m-m-m-m-X---X---"], bass=roam, beat="half", tunes=[("13 - - - 12 - 10 - | 9 - - - 12 - - - | 11 - - - 10 - 8 - | 9 - 11 - 12 - 14 -", dict(echo=.1))])
    s.part("4 5 6 4 2 5 4 5", gtr=["X-X-X-X-X-X-X-X-", "X-X-X-X-XXX-XXX-"], bass=["x-x-5-5-o-o-5-3-", "x-x-5-5-3-3-2-3-"], beat=[push] * 6 + ["fast"] * 2, crash=2, tunes=[(hook, V(up=-12, vowels="aoeia", people=2, grit=3.5)), (gang, dict(scream=True, people=4, vowels="e"))])
    s.write()


def complaint():       # THE (REGIONAL) NOISE COMPLAINT: a riff everybody plays at once, a church organ in the wrong building, a crowd that shouts back
    s = Band("race_22", 152, 32, 52, "dorian", 932, levels=dict(gtr=-4, bass=-1, keys=-3, lead=-1, sing=-2, scream=-6), kit=dict(kick=60, snare=212, ring=22), room=.14)
    riff = "1 - 3 1 4 - 3 1 | r 1 3 4 5 4 3 -"; low = ["x---3-x-4---3-x-", "..x-3-4-5-4-3---"]
    soul = dict(k="x.....x.x.......", s="....x.......x...", h="x.x.x.x.x.x.x.x.", j="x.x.x.x.x.x.x.x."); march = dict(k="x...x...x...x...", s="x...x...x...x...", j="..x...x...x...x.")
    call = "8 8 - 8 7 - 8 - | 10 - 8 - r - - - | 8 8 - 8 7 - 5 - | r - - - r - - - | 11 11 - 11 10 - 8 - | 11 - 10 - r - - - | 8 8 - 7 5 - 7 - | 8 - - - r - - -"; back = "r - - - r - - - | r - - - 8 - 8 - | r - - - r - - - | 8 - 8 - 8 - - -"
    hook = "10 - 10 - 10 8 10 - | 11 - - 10 - 8 - - | 8 - - - - - r - | r - 8 - 7 - 8 - | 10 - 10 - 10 8 10 - | 11 - - 10 - 11 - - | 9 - 9 - 11 - 9 - | 12 - - - - - - -"
    s.part("1 1 1 1", bass=["................", "................"] + low, beat=["none", "none", soul, soul], crash=0, tunes=[(riff, dict(tone="riff", echo=0, pan=0))])
    s.part("1 1 1 1 4 4 1 1", bass=["x---x---x---3-x-", "x---x---5---3---"], keys="..x...x...x...x.", beat=soul, tunes=[(call, V(vowels="aeoa", people=1)), (back, dict(scream=True, people=4, vowels="e"))])
    s.part("3 4 1 1 3 4 5 5", gtr="X-X-X-X-X-X-X-X-", tone="crunch", bass="x-x-x-x-x-x-5-3-", keys="X---------------", kgain=.8, beat=march, crash=2, tunes=[(hook, V(vowels="aoea", people=4))])
    s.part("1 1 1 1", bass=low, keys=["x..x..x.........", "..........x.x.x."], beat=dict(soul, p="....x.......x..."), tunes=[(riff, dict(tone="riff", echo=0, pan=0))])
    s.part("1 1", beat=dict(k="x...x...x...x...", p="....x.......x...", j="x.x.x.x.x.x.x.x."), crash=0, tunes=[("8 8 - 8 7 - 8 - | r - - - r - - -", V(vowels="aeoa", people=1)), ("r - - - r - - - | 8 - 8 - 8 - - -", dict(scream=True, people=4, vowels="e"))])
    s.part("3 4 1 1 5 5", gtr="X-X-X-X-X-X-X-X-", tone="crunch", bass="x-x-x-x-o-o-5-3-", keys="X---------------", beat=march, crash=1, tunes=[("10 - 10 - 10 8 10 - | 11 - - 10 - 8 - - | 8 - - - - - r - | r - 8 - 7 - 8 - | 9 - 9 - 11 - 9 - | 12 - - - - - - -", V(vowels="aoea", people=5))])
    s.write()


def dynamo():          # EXTRADITION: black suits, an empty street, two guitars that answer each other and a low voice that would rather stay on one note
    s = Band("race_23", 122, 26, 47, "minor", 933, levels=dict(gtr=-6, arp=-2, bass=1, drums=0, lead=-5, sing=-2), kit=dict(kick=56, snare=184, ring=19), room=.26)
    pick, reply = "3.2.3.5.3.2.3.4.", ("....X-----X-....", dict(shape="top", tone="edge", pan=-.7)); run = ["x-x-x-x-x-x-x-x-", "x-x-x-x-5-5-3-2-"]; high = ("XXXXXXXXXXXXXXXX", dict(shape="oct", tone="edge", pan=.7, gain=.75))
    tight = dict(k="x.......x.x.....", s="....x.......x...", h="xxxxxxxxxxxxxxxx"); wide = dict(k="x...x...x...x...", s="....x.......x...", h="..o...o...o...o.")
    verse = "r 5 5 5 5 - 5 - | 5 - 4 - r - - - | r 5 5 5 5 - 6 - | 5 - - - r - - - | r 5 5 5 5 - 5 - | 7 - 5 - r - - - | r 4 4 4 4 - 5 - | 4 - 2 - r - - -"
    hook = "8 8 8 - 8 8 - 7 | 7 - - - - - r - | 8 8 8 - 8 - 7 8 | 6 - - - r - - - | 8 8 8 - 8 8 - 9 | 9 - - - 7 - - - | 8 8 8 - 10 - 8 - | 8 - - - - - r -"
    still = "12 12 12 12 12 12 13 13 12 12 12 12 12 12 10 10 | 12 12 12 12 12 12 13 13 12 12 12 12 14 14 12 12 | 12 12 12 12 12 12 13 13 12 12 12 12 12 12 10 10 | 12 12 12 12 10 10 10 10 8 8 8 8 10 10 10 10 | 12 12 12 12 12 12 14 14 12 12 12 12 12 12 10 10 | 11 11 11 11 11 11 11 11 9 9 9 9 9 9 9 9"
    s.part("1 1 6 7", arp=pick, atone="crunch", bass=["................", "................"] + run, beat=["none", "none", tight, tight], crash=0)
    s.part("1 1 6 6 3 3 7 7", arp=pick, atone="crunch", gtr2=reply, bass=run, beat=tight, crash=8, tunes=[(verse, V(vowels="oeoa", people=1))])
    s.part("1 5 6 4 1 5 6 6", gtr="..X-..X-..X-..X-", shape="top", tone="edge", gpan=-.7, gtr2=high, bass=["x-x-x-x-o-x-5-3-", "x-x-o-x-5-5-3-2-"], beat=wide, crash=8, tunes=[(hook, V(vowels="aoeo", people=1))])
    s.part("1 1 6 6 3 7", arp=pick, atone="crunch", bass=run, beat=[tight, tight, wide, wide, wide, wide], tunes=[(still, dict(tone="twang", echo=0, pan=.5))])
    s.write(rms=-13.4)


def glitter():         # THE SURE SURE SURES: no bass player. A fuzz pedal, a floor tom and somebody who should not be standing on that amplifier
    s = Band("race_24", 108, 23, 52, "minor", 934, levels=dict(gtr=0, drums=2, sing=-1), kit=dict(kick=54, snare=200, ring=16), room=.16)
    strut = ["X--X--X-..X-X---", "X--X--X-X-X-X---"]; floor = dict(k="x.....x...x.....", s="............x...", t="3..3..2.3..3..2.", p="....x.......x...")
    open_ = dict(k="x.....x.x.x.....", s="....x.......x...", h="c...o...o...o...")
    verse = "8 - r 8 10 - 8 - | r - - - 7 8 r - | 8 - r 8 10 - 12 - | r - - - 10 8 r - | 8 - r 8 10 - 8 - | r - - - 7 8 r - | 11 - r 11 12 - 11 - | 10 - - 8 - - r -"
    hook = "11 - - 13 - 11 - - | 12 - - - - - 10 - | 11 - - 13 - 15 - - | 13 - - - 14 - r - | 15 - - 13 - 11 - - | 12 - - - - - - -"
    s.part("1 1/3 1 4/3", gtr=strut, tone="fuzz", beat=open_, crash=2)
    s.part("1 1 1 1 1 1 4 1", gtr="x.x.x.x.x.x.x.x.", shape="1", tone="edge", ggain=.45, gpan=.4, beat=floor, crash=0, tunes=[(verse, V(vowels="eaia", people=1))])
    s.part("4 1 4 6/7", gtr="X-X-X-X-X-X-X-X-", tone="fuzz", beat=open_, crash=1, fill=False, tunes=[(hook, V(vowels="aoia", people=1))])
    s.part("1", gtr="X...............", tone="fuzz", beat=dict(k="x...............", t="........3.3.2.1."), crash=0, fill=False, tunes=[("r - - 12 12 - r -", V(vowels="e", people=1))])
    s.part("4 1 4 6/7 4 1", gtr=["X-X-X-X-X-X-X-X-", "X-XXX-XXX-X-X-X-"], tone="fuzz", beat=open_, crash=1, tunes=[(hook, V(vowels="aoia", people=2))])
    s.write()


def leather():         # THE PEDALSTROKES: every string hit from above, dry as a bone, and a singer on the other end of a telephone
    s = Band("race_25", 164, 35, 57, "major", 935, levels=dict(gtr=-3, bass=-1, lead=-1, sing=-1, drums=0), kit=dict(kick=64, snare=218, ring=30, dead=True), room=.03, tin=("sing",))
    down = "xxxxxxxx"; other = ("..X-..X-..X-..X-", dict(shape="top", tone="edge", pan=.75)); clock = dict(k="x.......x.x.....", s="....x.......x...", h="x.x.x.x.x.x.x.x."); four = dict(k="x...x...x...x...", s="....x.......x...", h="x.x.x.x.x.x.x.x.")
    walk = ["x-x-x-x-3-3-5-5-", "x-x-x-x-5-5-3-2-"]
    verse = "r 8 8 8 - 9 8 - | 10 - 8 - r - - - | r 8 8 8 - 9 8 - | 6 - - - r - - - | r 8 8 8 - 10 8 - | 11 - 10 - 8 - r - | r 9 9 9 - 8 7 - | 5 - - - r - - -"
    hook = "11 11 - 10 11 - 13 - | 12 - - 11 - 9 - - | 10 10 - 8 10 - 12 - | 10 - - 8 - - r - | 11 11 - 10 11 - 13 - | 14 - - 12 - 9 - - | 8 - - - - - r - | r - - - r - - -"
    solo = "12 12 10 12 - 10 8 10 | 12 12 10 12 - 14 12 - | 13 13 11 13 - 11 8 11 | 12 - 11 9 - 7 9 - | 15 15 12 15 - 12 10 12 | 14 14 12 14 - 12 10 - | 13 - 11 13 - 15 13 11 | 14 - 12 - 11 - 9 -"
    s.part("1 1 4 5", gtr=down, tone="crunch", gpan=-.75, bass=["................", "................"] + walk, beat=[dict(k="x...x...x...x..."), four, clock, clock], crash=0, fill=False)
    s.part("1 1 6 6 4 4 5 5", gtr=down, tone="crunch", gpan=-.75, bass=walk, beat=clock, crash=0, fill=False, tunes=[(verse, V(up=-12, vowels="aeoa", people=1))])
    s.part("4 5 1 6 4 5 1 1", gtr=down, tone="crunch", gpan=-.75, gtr2=other, bass="x-x-x-x-x-x-x-x-", beat=four, crash=8, fill=False, tunes=[(hook, V(up=-12, vowels="aeoae", people=1))])
    s.part("1 3 4 5 1 3 4 5", gtr=down, tone="crunch", gpan=-.75, bass=walk, beat=clock, crash=0, tunes=[(solo, dict(tone="twang", up=0, pan=.6, echo=0))])
    s.part("4 5 1 6 4 5 1", gtr=down, tone="crunch", gpan=-.75, gtr2=other, bass="x-x-x-x-x-x-x-x-", beat=four, crash=8, fill=False, tunes=[(hook, V(up=-12, vowels="aeoae", people=1))])
    s.write()


def slowroll():        # DR. DRIVETRAIN: one chord, a round synth bass, a drum loop off a record, and a thin high line that swirls, slides and always comes home
    s = Band("race_26", 94, 20, 57, "minor", 936, low=45, swing=.2, levels=dict(bass=2, drums=3, keys=-10, lead=-3, gtr=-12), kit=dict(kick=52, snare=184, ring=18, dusty=True), room=.05, swirl=("lead",))
    roll = ["x--x..o-x...5-7-", "x--x..o-..7-5-3-"]; knock = [dict(k="x......x..x.....", s="....x.......x...", p="....x.......x...", h="x.xxx.x.x.xxx.x."), dict(k="x..x...x..x....x", s="....x.......x...", p="....x.......x...", h="x.xxx.x.x.xxx.o.")]
    line = "r - 12 14 15 - - - - - 14 - 12 - 10 - | 11 - 10 - 8 - - - - - r - r - 7 8 | r - 12 14 15 - - - - - 17 - 15 - 14 - | 12 - 11 10 8 - - - - - - - r - - -"
    turn = "15 - - - 14 - 15 - r - 12 - 14 - 15 - | 12 - 11 - 10 - 8 - - - - - r - - - | 15 - - - 14 - 15 - r - 17 - 15 - 14 - | 12 - 11 - 10 - 7 - 8 - - - - - r -"; slide = lambda **k: dict(glide=True, **k)
    s.part("1 1 1 1", bass=roll, btone="moog", beat=knock, crash=0, fill=False, tunes=[(line, slide())])
    s.part("1 1 1 1 1 1 1 1", bass=roll, btone="moog", beat=knock, keys=["X-------........", "..X-----........"], ktone="rhodes", gtr=["..c...c.c.c...c.", "..c...c...c.c.cc"], gpan=.5, crash=0, fill=False, tunes=[(line, slide(bars=(4, 8)))])
    s.part("6 5 1 1", bass=["x--x..o-x...5-7-", "x--x..o-..x-5-3-"], btone="moog", beat=knock, keys="X---------------", ktone="strings", crash=0, fill=False)
    s.part("1 1 1 1", bass=roll, btone="moog", beat=knock, keys=["X-------........", "..X-----........"], ktone="rhodes", crash=0, fill=False, tunes=[(turn, slide())])
    s.write(rms=-13.8)


def nodoors():         # COLD SET: a hard loop, a bass, two notes of piano, a synth that speaks up every fourth bar and somebody who is good with a record. The strings come round once
    s = Band("race_27", 88, 18, 53, "minor", 937, low=44, swing=.2, levels=dict(bass=1, drums=4, keys=-7, scratch=-6), kit=dict(kick=55, snare=202, ring=19, dusty=True), room=.05)
    hard = [dict(k="x.x....x..x.....", s="....x..g.g..x..g", h="x.x.x.x.x.x.x.x."), dict(k="x.x....x.xx...x.", s="....x..g.g..x...", h="x.x.x.x.x.x.x.o.")]; stop = dict(k="x.x....x........", s="....x...........", h="x.x.x.x.........")
    low = ["x-..x-.x-...3-4-", "x-..x-.x-..x7-5-"]; wander = ["x-----..x-5-..3-", "x-----..x---5-..", "x-----..x-3-..5-", "x-----..x---..>-"]
    bed = dict(keys=["x.....x.........", "x...............", "x.....x.........", "x..x............"], ktone=["piano", "piano", "piano", "stab"], btone="moog", crash=0, fill=False); cut = lambda pat, **k: (pat, dict(scratch=True, **k))
    s.part("1 1", beat=hard, bass=["................", low[1]], crash=0, fill=False, tunes=[cut("......c-r---c-c- | t-----.........."), cut("g-----.......... | ........d-----..", rec="chord", gain=.9)])
    s.part("1 1 1 1 1 1 1 1", bass=low, beat=hard * 3 + [hard[0], stop], **bed, tunes=[cut("................ | ..........c-r--- | ................ | ................ | ................ | ........s-fbc-.. | ................ | ................"),
        cut("................ | ................ | ................ | ........g-..c-c- | ................ | ................ | ................ | ........g-fbt---", rec="chord", gain=.9, echo=.4)])
    s.part("6 5 4 7", keys="X---------------", ktone="strings", bass=wander, btone="moog", beat=hard, crash=0, fill=False, tunes=[cut("................ | ............d--- | ................ | ................", rec="chord", gain=.9), cut("................ | ................ | ................ | ........c-c-r---", echo=.4)])
    s.part("1 1 1 1", bass=low, beat=hard + [hard[0], stop], **bed, tunes=[cut("................ | ........r---c-fb | ................ | ................"), cut("................ | ................ | ............s-g- | ........c-fbt---", rec="chord", gain=.9)])
    s.write(rms=-13.8)


def westside():        # COASTER BRAKE: a piano hit like a door through an amplifier that is not up to it, a machine that has five words, and a crowd that likes all of them and gets louder
    s = Band("race_28", 98, 20, 60, "mixo", 938, low=46, swing=.14, levels=dict(bass=1, drums=5, keys=-4, sing=-1, crowd=-5, gtr=-9), kit=dict(kick=54, snare=200, ring=16, dusty=True), room=.08, dirt=dict(sing=11, keys=3), swirl=("sing",))
    vamp = "1/1/7/4 " * 4; bang = ["x..x..x.x..x....", "x..x..x.x..xx.x."]; bounce = ["x-.xx-.ox-.xx-5-", "x-.xx-.ox-.xo-x-"]; party = dict(k="x..x...xx.x..x..", s="....x..g....x..g", p="....x.......x...", h="x.xxx.x.x.xxx.o.", j="..x...x...x...x.")
    hook = "8 8 - 8 r 7 8 - | r - - - r - - - | 8 8 - 8 r 10 11 10 | 8 - - - r - - - | 12 - 12 - r 11 10 8 | r - - - r - - - | 8 8 - 8 r 7 5 7 | 8 - - - r - - -"; hey = "r - - - r - - - | r - 8 - r - 8 8 | r - - - r - - - | r - - - 8 - 8 -"
    box = V(box=True, people=1, vowels="oaeiao", up=-12, grit=4); crowd = V(people=6, vowels="ea", ch="crowd", grit=6); quiet = "................"; riff = dict(tone="fuzz", gpan=.6)
    s.part("1/1/7/4 " * 2, keys=bang, ktone="piano", beat=dict(party, h=quiet, j=quiet), crash=0, fill=False, tunes=[("r - - - r - - - | r - 8 - r - 8 8", crowd)])
    s.part(vamp * 2, keys=bang, ktone="piano", gtr=[quiet] * 4 + bang * 2, **riff, bass=bounce, btone="moog", beat=party, crash=4, tunes=[(hook, box), (hey, crowd)])
    s.part("1 1 1 1", bass=["x-.x-.o-..x-7-5-", "x-.x-.o-..5-3-2-"], btone="moog", beat=dict(party, b="x..x..x..x..x.x."), crash=0, tunes=[("8 - r - 8 - r - | 8 - r - 8 - 8 8", crowd)])
    s.part(vamp, keys=bang, ktone="piano", gtr=bang, **riff, bass=bounce, btone="moog", beat=party, crash=2, fill=False, tunes=[(hook, dict(box, bars=(0, 4))), (hey, crowd)])
    s.part("1/1/7/4 " * 2, keys=bang, ktone="piano", gtr=bang, **riff, bass=bounce, btone="moog", beat=party, crash=1, tunes=[("r - 8 - r - 8 - | r - 8 - r - 8 8", crowd)])
    s.write(rms=-13.4)


# ---- machines
def kilometer():       # KETTENWERK: a sequence that never gets tired, somebody breathing in time, long cool chords, and robots who hum along in chords
    s = Machine("race_29", 140, 36, 48, "dorian", 941, low=45, levels=dict(kick=1, drums=-6, bass=-1, seq=-7, pad=-9, robot=-1, lead=-7, fx=-13), kit=dict(kick=58, snare=260, ring=34, dead=True), hall=(1.4, .14), sends=dict(pad=.8, robot=.35, lead=.7, seq=.25), echo=dict(seq=(.28, 3, .4), lead=(.3, 3, .45)),
                pump=dict(pad=.35, seq=.15), sweeps=dict(seq=([(0, 700), (8, 2600), (20, 1400), (28, 5000), (36, 700)], 1.4)), bass=(210, 1700, 15, 1.8)); s.thump(54, 3.2, 45, 13, 1.7, .7, .3)
    step = "1 8 5 8 3 8 5 10 1 8 5 8 7 5 3 5 | 1 8 5 8 3 8 5 10 1 8 12 8 10 8 7 5"; low = ["x..x..o.x..x.3.5", "x..x..o.x..x7.5."]; motor = [dict(k="x...x...x...x...", s="....x.......x...", h="..x...x...x...x."), dict(k="x...x...x...x..x", s="....x.......x..g", h="..x...x...x.x.x.")]
    air = lambda b: [s.put("fx", bp(s.noise(d), lo, hi) * np.hanning(int(SR * d)) * g, b, p, 1.0, side) for p, d, lo, hi, g, side in ((.0, .30, 900, 3200, .8, -.35), (.5, .36, 500, 2000, 1.0, .35))]      # in, out
    tune = "12 - - - 10 - 9 - | 10 - - - 8 - - - | 12 - - - 14 - 12 - | 13 - - - 11 - 9 - | 12 - - - 10 - 9 - | 10 - - - 8 - - - | 9 - 11 - 14 - 13 - | 11 - - - 9 - - -"
    parts, who, load, zero = "1 - r - 1 - r - | 3 - r - 1 - r -", "3 - 1 - - - r - | 1 3 - - - - r -", "1 - - - r - - - | 4 - 3 - - - r -", "1 - 3 1 - - r - | 4 - 3 - - - r -"
    says = lambda what, a, **k: ("robot", what, dict(bars=(a, a + 2), **k))
    s.run("1 1 1 1 1 1 1 1", ["none", "none"] + motor * 3, low, layers=[("beep", step), says(parts, 2), says(who, 6)])
    s.run("1 1 3 4 1 1 7 4", motor, low, layers=[("beep", step), ("pad", "", dict(which=(0, 2, 4, 6), attack=.3)), ("beep", tune, dict(ch="lead", up=12, width=.5, ring=.7, slide=.05))])
    s.run("6 6 7 7 1 1 1 1", [dict(h="x.x.x.x.x.x.x.x.")] * 4 + motor, ["x---........x---"] * 4 + low, layers=[("beep", step, dict(bars=(4, 8))), ("pad", "", dict(which=(0, 2, 4, 6), attack=.4)), says(load, 0), says(zero, 2), says(parts, 4), says(who, 6)])
    s.run("1 1 3 4 1 1 7 4 1 1 3 4", motor, low, layers=[("beep", step), ("pad", "", dict(which=(0, 2, 4, 6), attack=.3)), ("beep", tune, dict(ch="lead", up=12, width=.5, ring=.7, slide=.05, bars=(0, 8))), says(parts, 8), says(zero, 10)])
    for b in range(36): air(b)
    s.write(rms=-13.4)


# four from the same tent: the kick on every beat, the bass between them, and a woman who sings with no words at all while the drums are away
SHE = dict(people=3, vowels="aoua", grit=1.1, ch="vox")
TRANCE = dict(k="x...x...x...x...", p="....x.......x...", h="x.oxx.oxx.oxx.ox"); LIGHT = dict(k="x...x...x...x...", h="..o...o...o...o."); BUILD = [dict(k="x...x...x...x...", roll="1...1...1...1..."), dict(k="x...x...x...x...", roll="2.2.2.2.2.2.2.2."), dict(k="x.x.x.x.x.x.x.x.", roll="3.3.4.4.5.5.5.5."), dict(roll="4455566677788899")]


def greenlight():      # OVER & UNDERPASS: the big one. A pluck that opens like a door, dotted chords, hands up
    s = Machine("race_30", 138, 40, 54, "minor", 942, levels=dict(drums=-7.5, kick=2, bass=-2, pad=-10, pluck=-7, lead=-3, vox=0, fx=-11), hall=(2.6, .3), sends=dict(pad=.5, pluck=.5, lead=.4, vox=.8, drums=.06), echo=dict(pluck=(.42, 3, .5), lead=(.3, 3, .45), vox=(.24, 6, .4)),
                pump=dict(bass=.6, pad=.8, pluck=.45, lead=.4, fx=.4), sweeps=dict(pluck=([(0, 600), (8, 3500), (16, 1500), (24, 900), (28, 7500), (40, 7500)], .8)), bass=(260, 1500, 13, 2.0))
    roll, pick = "..xx..xx..xx..xx", ["0.23.2430.23.245", "0.23.2430.23.543"]; hands = "8 - - 10 - - 9 - | 8 - - 6 - - 5 - | 7 - - 10 - - 9 - | 9 - - 11 - - 12 - | 12 - - 10 - - 9 8 | 10 - - 8 - - 6 - | 10 - - 12 - - 14 - | 11 - - 9 - - 7 -"
    s.run("1 6 3 7 " * 2, [LIGHT] * 4 + [TRANCE] * 4, roll, layers=[("pluck", pick), ("rise", 2, dict(bars=(6, 8), gain=.7))])
    s.run("1 6 3 7 " * 2, TRANCE, roll, layers=[("pluck", pick), ("pad", "x.xx.xx.x.xx.xx.", dict(gain=.9)), ("fall", 2)])
    s.run("1 6 3 7 " * 3, ["none"] * 8 + BUILD, layers=[("fall", 3, dict(gain=.6)), ("pad", "", dict(which=(0, 2, 4, 8), attack=.4, gain=.65)), ("pluck", pick, dict(bars=(4, 8), gain=.45)), ("pluck", pick, dict(bars=(8, 12), gain=.8)), ("rise", 4, dict(bars=(8, 12))),
        ("voice", "r 5 - 8 - 7 8 - | 10 - 9 - 8 - - -", dict(SHE, bars=(0, 2))), ("voice", "r 5 7 - - 10 - 9 | 9 - - - 7 - - -", dict(SHE, bars=(2, 4))),
        ("voice", "r 5 - 8 - - 10 - | 12 - 10 - - - - -", dict(SHE, bars=(4, 6))), ("voice", "r 5 - 8 - - 10 - | 12 - 10 - - - - -", dict(SHE, bars=(4, 6), harm=-2, gain=.45)), ("voice", "r 8 10 - - 9 - 7 | 9 - - - 7 - - -", dict(SHE, bars=(6, 8))), ("voice", "r 8 10 - - 9 - 7 | 9 - - - 7 - - -", dict(SHE, bars=(6, 8), harm=-2, gain=.45))])
    s.run("1 6 3 7 " * 3, TRANCE, roll, layers=[("fall", 2), ("anthem", hands), ("pluck", pick, dict(gain=.8)), ("pad", "x.xx.xx.x.xx.xx."), ("voice", "r 5 - 8 - - 10 - | 12 - 10 - - - - -", dict(SHE, bars=(8, 10), gain=.8)), ("voice", "r 8 10 - - 9 - 7 | 9 - - - 7 - - -", dict(SHE, bars=(10, 12), gain=.8))])
    s.write()


def doors():           # PUDDLE LAB: slower and warmer. A piano, a bass that leans back, a voice from the next room
    s = Machine("race_31", 130, 36, 50, "minor", 943, levels=dict(drums=-7.5, kick=2, bass=0, pad=-9, pluck=-9, keys=-5, lead=-7, vox=0, fx=-12), hall=(2.8, .3), sends=dict(pad=.5, pluck=.8, keys=.35, lead=.6, vox=.8), echo=dict(pluck=(.5, 3, .55), vox=(.24, 6, .4), lead=(.35, 6, .4)), pump=dict(bass=.45, pad=.75, pluck=.3, keys=.35),
                sweeps=dict(pad=([(0, 900), (8, 2500), (18, 1500), (20, 6000), (36, 1200)], .4)), bass=(200, 900, 7, 1.9)); s.thump(49, 4.2, 38, 8, 1.9, .35)
    lean, bells = ["..x-..x-..o-..x-", "..x-..x-..x-..5-"], ["..0..3..2..4..3.", "..0..3..2..5..4."]; house = ["X--X--X---X--X--", "X--X--X---X-X---"]; soft = dict(k="x...x...x...x...", p="....x.......x...", h="..o...o...o...o.", j="x.x.x.x.x.x.x.x."); full = dict(soft, h="x.oxx.oxx.oxx.ox")
    high = "12 - - - 10 - 9 - | 8 - - - - - 9 - | 10 - - - 12 - 10 - | 9 - - - 7 - - - | 13 - - - 12 - 10 - | 12 - - - 8 - - - | 10 - 9 - 10 - 12 - | 11 - - - 9 - - -"
    s.run("6 1 3 7 " * 2, [LIGHT] * 2 + [soft] * 6, lean, layers=[("pluck", bells), ("pad", ""), ("keys", house, dict(tone="piano", up=12, bars=(4, 8)))])
    s.run("6 1 3 7 " * 3, [dict(j="x.x.x.x.x.x.x.x.")] * 8 + BUILD, layers=[("fall", 3, dict(gain=.7)), ("pad", "", dict(which=(0, 2, 4, 6), attack=.4)), ("keys", "X-------X-------", dict(tone="piano", up=12, gain=.7)), ("pluck", bells, dict(bars=(4, 12), gain=.8)), ("rise", 4, dict(bars=(8, 12), gain=.8)),
        ("voice", "r 5 8 - 9 - 8 - | 7 8 - - 5 - - -", dict(SHE, bars=(0, 2))), ("voice", "r 5 8 - 10 - 9 8 | 7 9 - - 7 - - -", dict(SHE, bars=(2, 4))),
        ("voice", "r 8 10 - 12 - 11 10 | 9 10 - - 8 - - -", dict(SHE, bars=(4, 6))), ("voice", "r 8 10 - 12 - 11 10 | 9 10 - - 8 - - -", dict(SHE, bars=(4, 6), harm=-2, gain=.45)), ("voice", "r 8 10 - - - 9 8 | 8 9 - - 7 - - -", dict(SHE, bars=(6, 8))), ("voice", "r 8 10 - - - 9 8 | 8 9 - - 7 - - -", dict(SHE, bars=(6, 8), harm=-2, gain=.45))])
    s.run("6 1 3 7 " * 4, full, lean, layers=[("fall", 2, dict(gain=.8)), ("pad", "x.xxx.xxx.xxx.xx", dict(which=(0, 2, 4, 6))), ("keys", house, dict(tone="piano", up=12)), ("pluck", bells), ("anthem", high, dict(up=12, spread=.08, low=.25, bars=(0, 8))),
        ("voice", "r 8 10 - 12 - 11 10 | 9 10 - - 8 - - -", dict(SHE, bars=(12, 14), gain=.85)), ("voice", "r 8 10 - - - 9 8 | 8 9 - - 7 - - -", dict(SHE, bars=(14, 16), gain=.85))])
    s.write(rms=-13.2)


def taillights():      # SUPER 8 & TUBE: the one for the tunnel. One note in the bass, an acid line that wakes up, two long notes at a time
    s = Machine("race_32", 134, 38, 52, "minor", 944, levels=dict(drums=-7.5, kick=3, bass=0, pad=-10, pluck=-10, acid=-5, lead=-6, vox=0, fx=-11), hall=(2.4, .28), sends=dict(pad=.5, pluck=.6, acid=.2, vox=.9, lead=.4), echo=dict(acid=(.25, 3, .4), pluck=(.4, 3, .5), vox=(.34, 3, .5), lead=(.3, 3, .4)), pump=dict(bass=.7, pad=.85, acid=.35, lead=.4),
                sweeps=dict(acid=([(0, 180), (8, 420), (16, 900), (18, 260), (25.5, 1900), (34, 1500), (38, 180)], 3.3)), bass=(150, 1900, 17, 3.0)); s.thump(48, 5.5, 36, 8, 2.8, .6)
    drive = [".xxx.xxx.xxx.xxx", ".xxx.xxx.xxx.xox"]; line = "1 1 8! 1 . 3~ 1 8 1! . 7 8~ 10! 8 7 . | 1 1 8! 1 . 3~ 1 8 12!~ 10 8 7~ 8! . 5 7"; gate = "x.x.xx.x.x.xx.xx"; punch = dict(TRANCE, h="xxoxxxoxxxoxxxox")
    stab = "8 8 r 8 r r 10 r | 8 8 r 8 r r 7 r | 10 10 r 10 r r 8 r | 9 9 r 9 r r 11 r"
    s.run("1 1 6 7 " * 2, [LIGHT] * 4 + [punch] * 4, drive, layers=[("acid", line), ("rise", 2, dict(bars=(6, 8), gain=.6))])
    s.run("1 1 6 7 " * 2, punch, drive, layers=[("fall", 2, dict(gain=.8)), ("acid", line), ("pad", gate, dict(which=(0, 4, 7)))])
    s.run("1 1 6 7 1 1 6 7 6 7", ["none"] * 6 + BUILD, layers=[("fall", 3), ("pad", "", dict(which=(0, 2, 4, 6), attack=.5)), ("pluck", "0..3..2..4..3..2", dict(bars=(2, 10))), ("acid", line, dict(bars=(6, 10))), ("rise", 4, dict(bars=(6, 10))),
        ("voice", "8 - - - - - 10 - | 10 - 9 - 8 - - -", dict(SHE, bars=(0, 2))), ("voice", "r 5 8 - 10 - - 9 | 9 - - - 7 - - -", dict(SHE, bars=(2, 4))),
        ("voice", "12 - - - - - 10 - | 10 - 9 - 8 - - -", dict(SHE, bars=(4, 6))), ("voice", "12 - - - - - 10 - | 10 - 9 - 8 - - -", dict(SHE, bars=(4, 6), harm=-2, gain=.45)), ("voice", "r 8 - 10 - - 9 - | 11 - - - 9 - - -", dict(SHE, bars=(6, 8))), ("voice", "r 8 - 10 - - 9 - | 11 - - - 9 - - -", dict(SHE, bars=(6, 8), harm=-2, gain=.45))])
    s.run("1 1 6 7 " * 3, punch, drive, layers=[("fall", 2), ("acid", line), ("pad", gate, dict(which=(0, 2, 4))), ("anthem", stab, dict(bars=(4, 12), up=12, low=.7)), ("voice", "8 - - - - - 10 - | 10 - 9 - 8 - - -", dict(SHE, bars=(0, 2), gain=.8)), ("voice", "12 - - - - - 10 - | 10 - 9 - 8 - - -", dict(SHE, bars=(8, 10), gain=.8))])
    s.write()


def signhere():        # DJ NIGHT SHIFT: the fast, sad one. Starts with a music box and ends with two of everything
    s = Machine("race_33", 140, 40, 59, "minor", 945, levels=dict(drums=-7.5, kick=2, bass=-1, pad=-9, pluck=-8, seq=-9, lead=-3, vox=0, fx=-11), hall=(3.0, .32), sends=dict(pad=.5, pluck=.7, seq=.5, lead=.45, vox=.85), echo=dict(pluck=(.4, 3, .5), seq=(.35, 3, .5), lead=(.32, 3, .45), vox=(.24, 6, .4)), pump=dict(bass=.55, pad=.8, pluck=.4, seq=.3, lead=.4),
                sweeps=dict(seq=([(0, 900), (8, 5000), (40, 5000)], .6)), bass=(240, 1700, 14, 2.3))
    gallop, box = [".xxx.xxx.xxx.xxx", ".xxx.xxx.xxx.o5x"], "8 r 10 r 12 r 10 8 r 10 r 12 14 r 12 r | 7 r 9 r 11 r 9 7 r 9 r 11 14 r 11 r | 8 r 10 r 12 r 10 8 r 10 r 12 15 r 12 r | 7 r 10 r 12 r 10 7 r 10 r 12 14 r 12 r"
    hands = "5 - - 8 - - 7 - | 6 - 5 - 4 - 2 - | 3 - - 5 - - 8 - | 7 - 5 - 4 - 3 - | 10 - - 8 - - 7 - | 9 - - 7 - - 6 - | 8 - 7 - 5 - 3 - | 5 - - 7 - - 4 -"; ride = dict(TRANCE, h="x.oxr.oxx.oxr.ox")
    s.run("6 7 1 3 " * 2, [LIGHT] * 2 + [TRANCE] * 6, gallop, layers=[("beep", box, dict(ring=12, up=0)), ("pad", "x..x..x...x..x..", dict(bars=(4, 8), gain=.8))])
    s.run("6 7 1 3 " * 3, ["none"] * 8 + BUILD, layers=[("fall", 3, dict(gain=.35)), ("pad", "", dict(which=(0, 2, 4, 6), attack=.5, gain=.65)), ("pluck", "0...2...3...2...", dict(bars=(0, 8), up=0, gain=.6)), ("beep", box, dict(ring=12, up=0, bars=(8, 12))), ("rise", 4, dict(bars=(8, 12))),
        ("voice", "r 5 3 - 5 - 3 - | 2 - - - - - r -", dict(SHE, bars=(0, 2))), ("voice", "r 1 3 - 4 - 3 - | 5 - - - 4 - 3 -", dict(SHE, bars=(2, 4))),
        ("voice", "r 3 5 - 6 - - - | r 4 5 - 7 - - -", dict(SHE, bars=(4, 6))), ("voice", "r 3 5 - 6 - - - | r 4 5 - 7 - - -", dict(SHE, bars=(4, 6), harm=-2, gain=.45)), ("voice", "r 7 8 - 7 5 - 4 | 5 - - - 3 - - -", dict(SHE, bars=(6, 8))), ("voice", "r 7 8 - 7 5 - 4 | 5 - - - 3 - - -", dict(SHE, bars=(6, 8), harm=-2, gain=.45))])
    s.run("6 7 1 3 " * 4, [TRANCE] * 8 + [ride] * 8, gallop, layers=[("fall", 2), ("anthem", hands, dict(up=12, bars=(0, 8))), ("anthem", hands, dict(up=12, harm=2, bars=(8, 16))), ("pad", "x.xx.xx.x.xx.xx."), ("pluck", "0.23.2430.23.245", dict(up=0, bars=(8, 16))),
        ("voice", "r 3 5 - 6 - - - | r 4 5 - 7 - - -", dict(SHE, bars=(12, 14), gain=.8)), ("voice", "r 7 8 - 7 5 - 4 | 5 - - - 3 - - -", dict(SHE, bars=(14, 16), gain=.8))])
    s.run("6 7 1 3", [TRANCE] * 3 + [dict(k="x...x...x...x...", roll="2.2.3.3.44556677")], gallop, layers=[("beep", box, dict(ring=12, up=0)), ("pad", "x..x..x...x..x..", dict(gain=.8))])
    s.write()


# three that bite
def nobrakes():        # DAS WUNDERKIND: a drum loop with its shirt off, a bass with a nail in it, a siren, and a chord that goes off like a horn
    s = Machine("race_34", 140, 34, 52, "phrygian", 946, low=40, levels=dict(loop=1, kick=0, drums=-8, bass=0, gtr=-5, lead=-5, keys=-1, fx=-10, acid=-7), hall=(.9, .12), sends=dict(lead=.5, keys=.4, loop=.1), echo=dict(keys=(.35, 3, .45), lead=(.3, 3, .4)), pump=dict(bass=.3, gtr=.25), dirt=dict(bass=5, keys=4, lead=4, loop=1.6),
                sweeps=dict(bass=([(0, 5000), (7.9, 5000), (8, 5000), (16, 5000), (16.1, 260), (22, 5000), (34, 5000)], 1.6), acid=([(0, 700), (16, 700), (22, 2400), (34, 1200)], 3.4)), bass=(500, 3500, 6, 5.0)); s.thump(52, 4, 40, 11, 3.2, .7, .32)
    s.loop_("X.x...x...X..x..", "....X..g.g..X..g", "x.x.x.o.x.x.x.x.", drive=3.6)
    breaks = "0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 | 0 1 2 3 4 5 2 7 0 9 10 4 12 13 4*2 15 | 0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 | 0 1 4 3 4 5 0 1 10 4 0 4*2 12 12 12*2 12*3"; room = "0 1 2 3 4 5 6 7 0 . . . . . . . | 0 1 2 3 4 5 2 7 0 9 10 4 12 13 4*2 15 | 0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 | 0 1 4 3 4 5 0 1 . . . . . . 4*2 4*3"; under = dict(k="x.....x...x.....", p="....x.......x...")
    nail = ["x-xx..o-x-..2-x-", "x-xx..o-x-..3-2-", "x-xx..o-x-..2-x-", "x-x-x-5-..5-4-2-"]; siren = "8 - - 9 - - 8 - | r - - - r - - - | 8 - - 9 - - 12 - | 13 - 12 - 9 - 8 -"; wall = ("rhythm", ["X--.X--.X-X-..X-", "X--.X--.XXX-X-X-"], dict(shape="5", tone="fuzz"))
    blast = lambda a, pat="........X-------": ("keys", pat, dict(tone="stab", up=12, bars=(a, a + 1), pan=0))
    s.run("1 1 1 1 1 1 1 1", ["none"] * 4 + [under] * 4, ["................"] * 4 + nail, layers=[("chop", room, dict(bars=(0, 4))), ("chop", breaks, dict(bars=(4, 8))), blast(0), blast(3), ("anthem", siren, dict(bars=(4, 8), spread=.3, low=.8))])
    s.run("1 1 1 2 1 1 1 2", under, nail, layers=[("chop", breaks), wall, ("anthem", siren, dict(bars=(4, 8), spread=.3, low=.8)), blast(3)])
    s.run("1 1 1 1 1 1", ["none"] * 4 + [dict(k="x...x...x...x..."), dict(roll="3.3.3.3.55667789")], nail, layers=[("chop", "0 . . . 4 . . . . . . . 4 . . . | 0 . . . 4 . . . . . 0 . 4 . 4*2 4*3", dict(gain=.7)), ("acid", "1 . 1! 8~ 1 . 2 1 . 1! . 9~ 8! . 2 1"), ("rise", 4, dict(bars=(2, 6))), blast(1, "......X---------"), blast(5, "....X---....X---")])
    s.run("1 1 1 2 " * 3, under, nail, layers=[("fall", 1), ("chop", breaks), wall, ("acid", "1 . 1! 8~ 1 . 2 1 . 1! . 9~ 8! . 2 1", dict(bars=(4, 12))), ("anthem", siren, dict(bars=(4, 12), spread=.3, low=.8)), blast(3), blast(7), blast(11)])
    s.write(rms=-12.4)


def sprokkitt():       # DROPOUT TWIN: a lullaby, and a drum kit in a wheel truing stand. The snare is always on two and four; everything between is up for grabs, and every fourth bar rolls right up to the next one
    s = Machine("race_35", 162, 40, 55, "minor", 947, levels=dict(loop=0, bass=-2, pad=-8, pluck=-6, acid=-7, lead=-6, fx=-12, kick=-2, drums=-10), hall=(2.6, .24), sends=dict(pad=.7, pluck=.6, lead=.8, loop=.07), echo=dict(pluck=(.4, 3, .5), lead=(.35, 6, .5), acid=(.2, 3, .35)), dirt=dict(loop=2.4), pump=dict(bass=.35, pad=.3),
                sweeps=dict(acid=([(0, 300), (8, 300), (16, 1600), (20, 500), (32, 700), (40, 2400)], 3.6), loop=([(0, 1300), (4, 8000), (20, 8000), (20.02, 1600), (24, 1600), (28, 8000), (40, 8000)], .3)), bass=(130, 500, 5, 1.7))
    s.loop_("X.x.......X..x..", "....X..g.g..X..g", "x.xxx.xxx.xxx.xo", pitch=1.16, drive=4.2, room=.12)
    walk = "0 . 2 . 4 . . 7 . 9 10 . 12 . . 15 | 0 . 2 . 4 . . 7 . 9 10 . 12 . 9*2 7*3 | 0 . 2 . 4 . . 7 . 9 10 . 12 . . 15 | 0 . 2 . 4 . 10 7 10 . 10*2 . 12 12*2 12*3 12*4"
    drill = "0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 | 0 1 2 3 4 5 2 7*2 10 9 10 11 12 13 14*2 7*3 | 0 1 0 3 4 7 6*2 7 10 9 2 10 12 9+3 9+5 9+7 | 0 1 2 7 4 5 10 9*2 10 2*2 10 7*3 12 12*2 12*3 12*4"
    wild = "0 1 2 9*3 4 5 2 7 10*2 9 10 7*4 12 13 9+4*2 15 | 0 2 10 7*2 4 7*3 6 9 10 2 10*3 11 12 9*4 14 4_5*2 | 0 1 2 3 4 9*6 2 7 10 7+7*4 10 2 12 7*2 4+5*3 9 | 0 10 2 7*2 4 10*2 9 7*3 10 4+2*2 10 4+4*2 12 12+3*3 12+6*4 12+9*6"
    song = "5 - 8 - 7 - 5 3 | 4 - - 3 - - 1 - | 3 - 5 - 8 - 10 - | 9 - - 7 - - 5 - | 12 - 10 - 8 - 7 8 | 6 - - 8 - - 5 - | 4 - 3 - 1 - 3 - | 2 - - - 5 - - -"; box = "0..2..4..3..2..1"; worm = "1 . 8! 1~ 3 . 1 13~ 12! . 1 1~ 6 5 . 8! | 1 1 . 10!~ 8 . 7~ 5 . 1 8! . 2~ 3 . 1"
    under = dict(k="x.x.......x.....", p="....x.......x...", h="x.x.x.x.x.x.x.xo"); sway = ["x-x---....x--x--", "x-x---..o-x-5-3-"]; nap = "1 6 3 7 4 6 4 5"; soft = ("pad", "", dict(which=(0, 2, 4, 8), attack=.4, spread=.2))
    tune = lambda **k: ("lead", song, dict(tone="bell", up=12, ch="lead", echo=0, **k))
    s.run("1 6 3 7 1 6 3 7", under, ["................"] * 4 + sway * 2, layers=[soft, ("pluck", box), ("chop", walk, dict(bars=(0, 4))), ("chop", drill, dict(bars=(4, 8))), tune(bars=(4, 8))])
    s.run(nap, under, sway, layers=[soft, tune(), ("chop", drill), ("acid", worm)])
    s.run(nap, [under] * 4 + [dict(h=under["h"])] * 4, sway, layers=[("pluck", box), ("chop", wild, dict(bars=(0, 4))), ("acid", worm, dict(bars=(0, 4))), ("chop", walk, dict(bars=(4, 8))), ("pad", "", dict(soft[2], bars=(4, 8)))])
    s.run("1 6 3 7 1 6 3 7", under, sway, layers=[soft, tune(), ("pluck", box), ("chop", walk, dict(bars=(0, 4))), ("chop", drill, dict(bars=(4, 8)))])
    s.run(nap, under, sway, layers=[soft, tune(), ("chop", drill, dict(bars=(0, 4))), ("chop", wild, dict(bars=(4, 8))), ("acid", worm), ("pluck", box, dict(gain=.7))])
    s.write(rms=-13.0)


def grinder():         # SHEFFIELD STAND: a kick drum in a stairwell, a 303 with no manners, and somebody stealing a bicycle in the middle distance
    s = Machine("race_36", 146, 36, 45, "phrygian", 948, levels=dict(kick=4, drums=-6, acid=0, fx=-5, bass=-3, seq=-9), kit=dict(kick=50, snare=180, ring=24), hall=(1.2, .16), sends=dict(drums=.25, fx=.4, seq=.5, acid=.12), echo=dict(seq=(.4, 3, .5), acid=(.16, 3, .3)), pump=dict(bass=.9, acid=.3, fx=.55), dirt=dict(kick=3.2, acid=5, bass=3),
                sweeps=dict(acid=([(0, 220), (12, 700), (16, 1400), (18, 300), (21.8, 2600), (22, 900), (30, 2800), (36, 220)], 3.8)), bass=(110, 260, 4, 3.0)); s.thump(46, 6.5, 30, 6.5, 5.0, .8, .40)
    pound, more = dict(k="x...x...x...x...", h="..o...o...o...o."), dict(k="x...x...x...x...", p="....x.......x...", h="xxoxxxoxxxoxxxox"); trip = dict(k="x...x...x..x..x.", p="....x.......x..x", h="xxoxxxoxxxoxxxox"); rumble = "..x-..x-..x-..x-"
    worm = "1 1! 1 13~ 1 . 1 2!~ 1 1 8! . 1 9~ 8! 1 | 1 1! 1 13~ 1 . 1 2!~ 1 15!~ 13 . 2~ 1 8! 9"; siren = "8 r r 8 r r 9 r 8 r r 8 r r 7 r"
    def steel(bar, where, d, f, g=1.0):      # a disc on a lock: too many harmonics that are not related, and sparks
        t = t_(d); w = f * (1 - .16 * np.minimum(1, t * 3) + .012 * np.sin(2 * np.pi * 31 * t)); a = 2 * np.pi * np.cumsum(w) / SR; x = np.sin(a + 3.1 * np.sin(a * 1.414) + 1.7 * np.sin(a * 3.77)) + .5 * bp(s.noise(d + .001)[:len(t)], 2500, 9000)
        x = bp(np.tanh(3 * x), 500, 7000) * np.minimum(1, t * 30) * np.minimum(1, (d - t) * 20) * (.75 + .25 * np.sign(np.sin(2 * np.pi * 146 / 60 * 4 * t)))
        for take, side in ((0, -.7), (300, .7)): s.put("fx", np.roll(x, take), bar, where, g, side)
    s.run("1 1 1 1 1 1 1 1", [pound] * 4 + [more] * 3 + [trip], rumble, layers=[("acid", worm)])
    s.run("1 1 1 1 1 1 1 2", [more] * 3 + [trip], rumble, layers=[("acid", worm), ("beep", siren, dict(up=12, ring=5))])
    s.run("1 1 1 1 1 1", ["none", "none", dict(roll="1...2...1...2..."), dict(k="x...x...x...x...", roll="2.2.3.3.2.2.3.3."), dict(k="x.x.x.x.x.x.x.x.", roll="3.4.3.4.4.5.4.5."), dict(k="xxxxxxxx........", roll="5566778899......")], layers=[("fall", 2), ("acid", worm), ("rise", 5, dict(bars=(1, 6)))])
    s.run("1 1 1 2 " * 3 + "1 1", [more] * 3 + [trip], rumble, layers=[("fall", 1), ("acid", worm), ("beep", siren, dict(up=12, ring=5, bars=(4, 14)))])
    for b in (3, 7, 11, 15): steel(b, .5, .75, 1150)
    for b, f in ((16, 900), (18, 1100), (20, 1350)): steel(b, 0, 2.2, f, .8)
    for b in range(22, 36, 2): steel(b, .25, .34, 1500); steel(b, .625, .5, 1150); steel(b + 1, .75, .38, 1700 if b % 4 else 950)
    s.write(rms=-12.2)


# ---- two with a guitar in front
def buzzer():          # THE GLASS JAWS: clean guitars with good manners, chords from a better neighborhood, a bass that has somewhere to be, a voice that leaves messages
    s = Band("race_37", 122, 27, 57, "major", 949, low=45, levels=dict(gtr=-1, arp=-3, bass=0, drums=0, keys=-10, lead=-2, sing=-2), kit=dict(kick=60, snare=214, ring=27, dead=True), room=.07)
    jangle, reply = "0.3.2.5.3.2.5.3.", ("..x...x..x..x...", dict(shape="9", tone="clean", pan=.75, gain=.9)); step = ["x--x..5-x-6-5-3-", "x--x..5-6-5-3->-", "x--x..3-5-6-o---", "x--xx-5-3-2-x->-"]; crisp = dict(k="x..x....x.x.....", s="....x..g....x..g", h="x.x.x.x.x.x.x.xo"); lift = dict(k="x...x...x...x...", s="....x.......x...", h="..o...o...o...o.", j="x.xxx.xxx.xxx.xx")
    strum = ["X--xX--x..X-x-X-", "X--xX--x..X-xxX-"]; hook = "12 - 11 9 - 8 9 - | 12 - 10 - 9 - 7 - | 10 - 9 8 - 6 8 - | 9 - - 12 - - 11 -"
    verse = "r r r r r r 5 - - 10 - - - - 9 - | - - 8 - - - - - r r 8 - 7 - 6 - | - - - - - - r r r r r r 6 - 11 - | - - - 9 - - - - 7 - - - r r r r | r r 12 - - - - - 10 - - 9 - - 8 - | - - - - 10 - - - - - r r r r 13 - | - - - - 11 - - 9 - - - - 13 - - - | 12 - - - 11 - - - 9 - - - - - r r"
    chorus = "13 - - 12 - 10 - - | 11 - - 9 - - r - | 12 - - 10 - 9 - - | 10 - - - 8 - r - | 13 - - 12 - 13 - - | 14 - - 12 - - 11 - | 10 - - - - - r -"
    s.part("4 3 2 5", gtr=strum, shape="7", tone="clean", gpan=-.65, bass=["................", "................"] + step[2:], beat=["tick", "tick", crisp, crisp], crash=0, tunes=[(hook, dict(tone="twang", pan=.35, echo=.12))])
    s.part("1 6 4 5 1 6 2 5", arp=jangle, gtr2=reply, bass=step, beat=crisp, crash=0, tunes=[(verse, V(vowels="oueoa", people=1, over=True))])
    s.part("4 5 3 6 4 5 1", gtr=strum, shape="7", tone="clean", gpan=-.65, gtr2=("X-X-X-X-X-X-X-X-", dict(shape="top", tone="clean", pan=.65, gain=.6)), bass=["x-x-5-x-6-5-3-5-", "x-x-3-5-6-5-3->-"], beat=lift, crash=4, tunes=[(chorus, V(vowels="aoueo", people=2)), (chorus, V(vowels="aoueo", people=1, harm=-2, gain=.45))])
    s.part("4 3 2 5 4 3 2 5", gtr=strum, shape="7", tone="clean", gpan=-.65, arp=[jangle], again=.7, bass=step, beat=[crisp, crisp, crisp, crisp, lift, lift, lift, lift], keys="..x...x...x...x.", ktone="rhodes", tunes=[(hook, dict(tone="twang", pan=.35, echo=.12)), ("r - - - r - - - | r - - - r - - - | 13 - - 12 - 10 - - | 11 - - 9 - - - -", V(vowels="uo", people=3, gain=.7, bars=(4, 8)))])
    s.write(drive=1.3, rms=-14.0)


def knees():           # THE KNEECAPS: one acoustic guitar and too many words, then the rest of them fall down the stairs in tune. A singer who goes up when anybody else would go down
    s = Band("race_38", 138, 30, 50, "major", 950, low=43, levels=dict(gtr=0, bass=-3, drums=0, lead=-2, keys=-9, sing=0, crowd=-7), kit=dict(kick=58, snare=206, ring=21), room=.08)
    wood, fast = ["X-X-XXX-X-XXX-XX", "X-X-XXX-X-X-XXXX"], ["X-XXX-XXX-XXX-XX"]; amble = ["x---5---x---5-3-", "x---5---3---2---"]; run = ["x-x-5-5-x-x-3-5-", "x-x-3-3-5-5-6->-"]; clap = dict(k="x.......x.......", p="....x.......x...", j="..x...x...x...x."); kit = dict(k="x..x..x.x..x....", s="....x.......x...", h="x.x.x.x.x.x.x.x.", j="..x...x...x...x."); big = dict(k="x..x..x.x.x.x...", s="....x.......x.xx", h="c...o...o...o...", j="x.x.x.x.x.x.x.x.")
    verse = "10 10 9 8 - 10 12 - | 13 - 12 10 - 8 r - | 8 8 9 10 - 9 8 6 | 9 - - 5 - - r - | 10 10 9 8 - 10 12 - | 15 - - 14 - 12 - - | 13 - 12 10 - 8 9 - | 8 - - - - - r -"
    yelp = "15 - 14 12 - 10 12 - | 13 - 15 - 17 - - - | 16 - 14 - 12 - 11 - | 12 - - 10 - - r - | 15 - 14 12 - 10 12 - | 13 - 15 - 18 - 17 - | 16 - - 14 - - 12 - | 15 - - - - - r -"
    pick = "10 - 12 13 - 12 10 12 | 8 - 10 12 - 10 8 6 | 13 - 11 10 - 8 6 8 | 9 - 11 12 - 14 12 11"
    s.part("1 6 4 5", gtr=wood, shape="full", tone="wood", bass=["................", "................"] + amble, beat=["none", "none", clap, clap], crash=0, tunes=[("13 - 11 10 - 8 6 8 | 9 - 11 12 - 14 12 11", dict(tone="twang", pan=.4, echo=.08, bars=(2, 4)))])
    s.part("1 3 4 5 1 6 2/5 1", gtr=wood, shape="full", tone="wood", bass=amble, beat=[clap] * 4 + [kit] * 4, crash=0, tunes=[(verse, V(up=0, vowels="aeoaie", people=1, grit=1.6))])
    s.part("4 1 5 6 4 2 5 1", gtr=fast, shape="full", tone="wood", gtr2=("X-X-X-X-X-X-X-X-", dict(shape="top", tone="edge", pan=.6, gain=.7)), bass=run, beat=big, crash=4, tunes=[(yelp, V(up=-12, vowels="aeoai", people=2, grit=1.8)), ("r - - - r - - - | 13 - - - 15 - - - | r - - - r - - - | 12 - - - 10 - - - | r - - - r - - - | 13 - - - 11 - - - | r - - - r - - - | 12 - 12 - 12 - - -", V(up=-12, vowels="ou", people=4, ch="crowd"))])
    s.part("6 3 4 1", gtr="X---------------", shape="full", tone="wood", bass="x-------5-------", beat=dict(j="..x...x...x...x."), crash=0, tunes=[("r 10 9 8 - 6 8 - | 7 - - 5 - - r - | r 6 8 11 - 10 8 - | 10 - - - 9 - 8 -", V(vowels="oae", people=1))])
    s.part("1 6 4 5 1 6", gtr=fast, shape="full", tone="wood", gtr2=("X-X-X-X-X-X-X-X-", dict(shape="top", tone="edge", pan=.6, gain=.7)), bass=run, beat=big, crash=2, tunes=[(pick, dict(tone="twang", pan=.4, echo=.08, harm=2)), ("15 - - - 12 - - - | 13 - - - 10 - - - | 13 - - - 15 - - - | 16 - - - 14 - - -", V(up=-12, vowels="ao", people=4, ch="crowd"))])
    s.write(drive=1.4, rms=-13.4)


# ---- not a race: the save slots
def slots():           # everybody in the van, and the van has a horn section: ska punk, chops on the off-beat, a bass out for a walk, then all of it at once
    s = Band("slots", 172, 32, 58, "major", 920, low=40, levels=dict(gtr=-2, bass=-3, drums=1, horns=-1, keys=-13), kit=dict(kick=60, snare=230, ring=24), room=.10)
    chop, organ = "..x...x...x...x.", "..x...x...x...x."
    walk = ["x---3---5---6---", "o---6---5---3---", "x---3---5---3---", "x---2---3---5---"]; run = ["x-x-3-3-5-5-6-5-", "x-x-3-3-5-5-3-2-"]
    steady = dict(k="x.......x.......", s="....x.......x...", h="..o...o...o...o."); lift = dict(k="x...x...x...x...", s="....x.......x...", h="..o...o...o...o.", j="x.x.x.x.x.x.x.x.")
    jump = dict(k="x...x.x...x.x...", s="....x.......x...", h="o...o...o...o..."); race = dict(k="x...x...x...x...", s="..x...x...x...x.", h="c...o...o...o...")
    call = "8 r 8 10 - 8 10 12 | 13 - - 11 - - 8 - | 12 r 12 10 - 12 10 8 | 9 - 9 - 9 - r -"; under = "5 r 5 8 - 5 8 10 | 11 - - 8 - - 6 - | 10 r 10 8 - 10 8 5 | 7 - 7 - 7 - r -"
    hook = "12 12 r 10 r 12 13 - | 12 - 10 - 8 - r - | 11 11 r 9 r 11 13 - | 12 - 11 - 9 - r - | 12 12 r 10 r 12 15 - | 13 - 12 - 10 - 8 - | 11 - 13 - r 13 11 - | 9 r 9 11 12 - - -"
    below = "10 10 r 8 r 10 10 - | 10 - 8 - 6 - r - | 9 9 r 6 r 9 11 - | 9 - 9 - 7 - r - | 10 10 r 8 r 10 12 - | 10 - 10 - 8 - 6 - | 8 - 11 - r 11 8 - | 7 r 7 9 9 - - -"
    lazy = "10 - - 8 - - 5 - | r - 5 6 8 - r - | 11 - - 8 - - 6 - | r - 6 8 11 - r - | 10 - - 12 - - 10 - | 8 - 6 - r - - - | 9 - - 11 - - 9 - | 7 - 5 - r - - -"
    s.part("1 4 1 5", gtr=["X-------X-------", "X-------X-------", "X-------X-------", "X---X---X-------"], bass=["x-x-x-x-x-x-5-5-", "x-x-x-x-x-x-5-3-"], beat=jump, crash=2, tunes=[(call, dict(horns=True, low=under))])
    s.part("1 1 4 4 1 6 2 5", gtr=chop, shape="top", tone="edge", gpan=.45, ggain=.9, keys=organ, bass=walk, beat=steady, crash=8, tunes=[(lazy, dict(tone="twang", up=-12, echo=.12))])
    s.part("1 6 2 5 1 6 4 5", gtr=EIGHTHS, bass=run, beat=jump, crash=2, tunes=[(hook, dict(horns=True, low=below))])
    s.part("6 4 2 5", gtr=chop, shape="top", tone="edge", gpan=.45, ggain=.9, keys=organ, bass=["o-o-5-5-3-3-5-5-", "x-x-3-3-5-5-6-6-", "o-o-5-5-3-3-2-2-", "x-x-2-2-3-3-5-5-"], beat=lift, crash=0, tunes=[("r - - - - - 8 - | r - - - - - 8 - | r - - - - - 9 - | 5 - 7 - 9 - 11 -", dict(horns=True, low="r - - - - - 6 - | r - - - - - 6 - | r - - - - - 6 - | 2 - 5 - 7 - 9 -"))])
    s.part("1 6 2 5 1 6 4 5", gtr=EIGHTHS, gtr2=(chop, dict(shape="top", tone="edge", gain=.5, pan=0)), bass=run, beat=[race, race, race, race, jump, jump, jump, jump], crash=2, tunes=[(hook, dict(horns=True, low=below))])
    s.write(drive=1.5, rms=-14.5)


# ---- not a race either: the ending. scripts/ending.gd cuts to these 44 bars of 1.4 seconds: 18 of party, 21 of credits with a new face every 3, 4 for the last card, one to let it ring out
def lastcall():        # everybody still up at four in the morning, and somebody plugs in: two guitars, a bass, drums in a hurry, and never more than one tune at a time
    s = Band("ending", 240 / 1.4, 44, 51, "major", 930, low=39, room=.07, levels=dict(gtr=0, bass=-3, drums=2, lead=-2), kit=dict(kick=62, snare=224, ring=25))
    skate, gallop = "X-X-XXX-X-X-XXX-", "m-mmX-m-m-mmX-X-"
    run = dict(k="x...x.x...x.x...", s="....x.......x...", h="x.x.x.x.x.x.x.x."); lift = dict(k="x...x.x...x.x...", s="....x.......x...", h="o...o...o...o..."); race = dict(k="x...x...x...x...", s="..x...x...x...x.", h="c...o...o...o...")
    stop = dict(k="x...x...x.......", s="..x...x.........", h="x.x.x.x.c.......")
    call = "10 - 12 - 13 12 - 10 | 9 - 10 - 7 - - - | 8 - 11 - 13 11 - 8 | 9 - - - - - - - | 10 - 12 - 13 12 - 14 | 15 - 14 - 12 - - - | 13 - 12 - 11 - 10 - | 9 - 10 - 11 - 9 -"
    shout = "13 - 13 12 - 11 - 10 | 12 - - 10 - 8 - - | 11 - 11 12 - 11 - 9 | 10 - - - 8 - 7 - | 13 - 13 12 - 13 - 15 | 14 - - 12 - 11 - 9 | 11 - 12 - 14 - 16 - | 15 - - - - - - -"
    chase = "8m 8 10 8m 12 8m 10 8 | 7m 7 9 7m 10 7m 9 7 | 8m 8 11 8m 13 8m 11 8 | 9 11 12 14 12 11 9 7"
    s.part("1 1", gtr=["m-m-m-m-m-m-m-m-", "m-m-m-m-X-X-X-X-"], gpan=-.7, beat=["none", dict(s="........x.x.xxxx", k="........x...x...")], crash=0, fill=False)
    s.part("1 3 4 5 1 6 4 5", gtr=[skate, skate, "X-X-X-X-X-------", skate], bass=["x-x-x-x-x-x-5-3-", "x-x-x-x-x-x-3-2-", "x-x-x-x-x-------", "x-x-x-x-5-5-3-2-"], beat=[run, run, stop, run, run, run, run, run], tunes=[(call, dict(echo=.06))])
    s.part("4 1 5 6 4 5 5", gtr=["X-X-X-X-X-X-X-X-", skate], bass="x-x-x-x-x-x-x-5-", beat=[lift, lift, lift, lift, race, race, race], crash=2, tunes=[(shout, dict(echo=.06))])
    s.part("1", gtr="X---------------", bass="x---------------", beat=dict(k="x...............", h="c..............."), crash=1, fill=False, tunes=[("15 - - - - - - -", dict(echo=.06))])
    s.part("6 4 1 5", bass=["o-o-5-5-x-x-3-5-", "o-o-5-5-x-x-3-5-", "o-o-5-5-3-3-2-3-", "x-x-x-x-5-5-o-o-"], gtr=["................", "X-------........", "X-------........", gallop], beat=["stomp", "stomp", "stomp", dict(k="x...x...x...x...", s="x.x.x.x.xxxxxxxx")], crash=0, fill=False)
    s.part("1 5 4 5 1 3 4 5", gtr=[gallop, gallop, gallop, "X-X-X-X-X-X-X-X-"], bass="x-xxx-xxx-xxx-5-", beat=run, tunes=[(chase, dict(tone="riff", bars=(0, 4), echo=0)), (call, dict(bars=(4, 8), echo=.06))])
    s.part("4 1 5 6 4 5 5 6 5", gtr=["X-X-X-X-X-X-X-X-", skate], bass="x-x-x-x-x-x-5-3-", beat=[lift, lift, lift, lift, race, race, race, race, dict(k="x...x...x...x...", s="x...x...x.x.xxxx", h="c...c...c...c...")], crash=2, fill=False, tunes=[(shout, dict(bars=(0, 7), echo=.06)), ("13 - 12 - 10 - 12 - | 14 - - - - - - -", dict(bars=(7, 9), echo=.06))])
    s.part("1 6 4 1", gtr=[skate, skate, "X-X-X-X-X---X---", "X---------------"], bass=["x-x-x-x-x-x-5-3-", "x-x-x-x-x-x-3-2-", "x-x-x-x-x---5---", "x---------------"], beat=[race, race, dict(k="x...x...x...x...", s="..x...x.x...x...", h="c...c...c...c..."), dict(k="x...............", h="c...............")], crash=2, fill=False, tunes=[("10 - 12 - 13 12 - 14 | 15 - 14 - 12 - - - | 13 - 12 - 11 - 9 - | 8 - - - - - - -", dict(harm=2, echo=.06))])
    s.part("1", crash=0, fill=False)
    s.write(rms=-12.9)


SONGS = {"slots": slots, "ending": lastcall, "race_9": tank, "race_10": grease, "race_11": rites, "race_12": headwind, "race_13": kisses, "race_14": pennies, "race_15": crash_, "race_16": avalanche, "race_17": flights, "race_18": dock, "race_19": velodrome, "race_20": elevator,
         "race_21": sparekey, "race_22": complaint, "race_23": dynamo, "race_24": glitter, "race_25": leather, "race_26": slowroll, "race_27": nodoors, "race_28": westside,
         "race_29": kilometer, "race_30": greenlight, "race_31": doors, "race_32": taillights, "race_33": signhere, "race_34": nobrakes, "race_35": sprokkitt, "race_36": grinder, "race_37": buzzer, "race_38": knees}
if __name__ == "__main__":
    jobs = [mp.get_context("fork").Process(target=SONGS[n]) for n in sys.argv[1:] or SONGS]      # each song renders on its own core
    for j in jobs: j.start()
    for j in jobs: j.join()
    assert not any(j.exitcode for j in jobs), "a song failed to render"
    print("songs:", len(jobs))
