"""Writes race_9 to race_28: pop punk, emo, screamo, dance punk, garage rock and slow synth-bass hip-hop, played by band.py. Every tune, riff and beat is our own.
Name songs to render only those: make_songs.py race_11 race_20"""
import multiprocessing as mp, sys
from band import Band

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


# ---- not a race: the save slots
def slots():           # the shop before anybody else is up: a guitar that will not sit down, a music box, somebody tapping on the bench
    s = Band("slots", 112, 20, 55, "major", 920, levels=dict(arp=0, lead=-3, bass=-3, drums=-9, keys=-11, gtr=-8), kit=dict(kick=54, snare=240, ring=44, dead=True), room=.2)
    pick = ["0.2.31.2", "0.2.3.12", "0.2.31.2", "0.2.3.5."]; walk = ["x-----5---x-3---", "x-----5---3-2---"]
    tap = dict(k="x.......x.......", s="....g.......g..g", j="..x...x...x...x."); skip = dict(k="x.....x.x.......", p="....x.......x...", s="..g....g..g....g", j="..x...x...x...x.")
    box = "5 - 8 - r 7 8 - | 10 - - 9 8 - r - | 6 - 8 - r 7 8 - | 9 - - - r - - -"; tune = "5 5 6 5 r 3 5 - | 8 - 7 5 r 3 - - | 4 4 6 4 r 6 8 - | 7 - 5 - r - 2 - | 5 5 6 5 r 8 10 - | 9 - 8 7 r 5 - - | 6 - 8 - 7 - 6 - | 5 - - - r - - -"
    s.part("1 6 4 5", arp=pick, crash=0, fill=False, tunes=[(box, dict(tone="bell", up=12, gain=.8))])
    s.part("1 3 4 5 1 6 4 1", arp=pick, bass=walk, beat=tap, crash=0, fill=False, tunes=[(tune, dict(tone="twang", up=0, echo=.2))])
    s.part("6 3 4 1 6 3 4 5", arp=pick, bass=walk, beat=skip, keys="..x...x...x...x.", crash=0, fill=False, tunes=[(box, dict(tone="bell", up=12, gain=.7, bars=(0, 4))), (tune, dict(tone="twang", up=0, echo=.2, bars=(4, 8)))])
    s.write(drive=1.2, rms=-17.5)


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
         "race_21": sparekey, "race_22": complaint, "race_23": dynamo, "race_24": glitter, "race_25": leather, "race_26": slowroll, "race_27": nodoors, "race_28": westside}
if __name__ == "__main__":
    jobs = [mp.get_context("fork").Process(target=SONGS[n]) for n in sys.argv[1:] or SONGS]      # each song renders on its own core
    for j in jobs: j.start()
    for j in jobs: j.join()
    assert not any(j.exitcode for j in jobs), "a song failed to render"
    print("songs:", len(jobs))
