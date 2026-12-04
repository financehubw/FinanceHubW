import ingest_voice as v


def words(s, t0=0.0):
    return [{"w": w, "n": v.norm(w), "t": t0 + k * 0.3, "e": t0 + k * 0.3 + 0.25} for k, w in enumerate(s.split())]


def test_keeps_last_clean_take():
    tw = words("it did not get better two years later the bank lost sorry two years later the bank lost")
    takes = v.find_takes(tw, "Two years later, the bank lost.", 0)
    assert len(takes) == 2 and tw[takes[-1][0]]["n"] == "two"


def test_incomplete_take_ignored():
    tw = words("it did not get uh it did not get better")
    takes = v.find_takes(tw, "It did not get better.", 0)
    assert [t[0] for t in takes] == [5]
