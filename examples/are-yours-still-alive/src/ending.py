"""Final facial animation and the timed hold for the titles."""
START = 141.0
SOURCE_CUT = 141.65
CUT = 141.75
BLACK = 2.
TITLE = CUT + BLACK
BYLINE = TITLE + 1.15
END_TIME = TITLE + 3.60

def performance(t):
    """Add 100 ms within the word. Keep the attack and final breath at 1x."""
    u = min(1., max(0., (t - START - .048) / .62))
    return t - (CUT - SOURCE_CUT) * u * u * (3. - 2. * u)
