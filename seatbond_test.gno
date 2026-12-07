package seatbond

import (
	"chain"
	"chain/banker"
	"strings"
	"testing"
	"time"
)

const pkg = "gno.land/r/g18fgpe74qtv9m8edu5f50x4l89vl72ym2sgrn3z/seatbond"

func setup() address {
	events = nil
	reputations = make(map[string]Reputation)
	host := testAddress("host")
	testing.SetRealm(testing.NewUserRealm(host))
	stamp(100, 0)
	testing.IssueCoins(chain.PackageAddress(pkg), chain.NewCoins(chain.NewCoin("ugnot", 1000000)))
	return host
}
func balance(w address) int64 { return banker.NewReadonlyBanker().GetCoin(w, "ugnot") }
func TestLifecycleAndDust(cur realm, t *testing.T) {
	host := setup()
	testing.SetRealm(testing.NewUserRealm(host))
	Create(cross(cur), 1, "Workshop", "Build something useful", "Tavern room", 3, 5, 200, 300, 400, "split", HashCode(1, "welcome"))
	a := testAddress("a")
	b := testAddress("b")
	c := testAddress("c")
	w := testAddress("wait")
	for _, who := range []address{a, b, c, w} {
		testing.SetRealm(testing.NewUserRealm(who))
		stamp(110, 5)
		Join(cross(cur), 1)
	}
	equal(t, "waitlist", events[0].Entries[3].State)
	testing.SetRealm(testing.NewUserRealm(a))
	stamp(300, 0)
	before := balance(a)
	CheckIn(cross(cur), 1, "welcome")
	equal(t, before+5, balance(a))
	testing.SetRealm(testing.NewUserRealm(b))
	stamp(399, 0)
	CheckIn(cross(cur), 1, "welcome")
	testing.SetRealm(testing.NewUserRealm(host))
	stamp(400, 0)
	ba := balance(a)
	bb := balance(b)
	bw := balance(w)
	Settle(cross(cur), 1)
	equal(t, ba+2, balance(a))
	equal(t, bb+3, balance(b))
	equal(t, bw+5, balance(w))
	equal(t, 1, reputations[string(c)].Missed)
	equal(t, 1, reputations[string(a)].Attended)
	equal(t, 66, reputations[string(host)].RateSum)
	equal(t, "event is closed", revive(func() { Settle(cross(cur), 1) }))
	for _, pair := range [][2]string{{"", "SeatBond"}, {"event/1", "5 GNOT"}, {"person/" + string(a), "Attendance rate:** 100%"}, {"event/999", "Event not found"}, {"invalid", "Page not found"}} {
		truth(t, strings.Contains(Render(pair[0]), pair[1]))
	}
}
func TestWaitlistPromotionAndWithdrawal(cur realm, t *testing.T) {
	setup()
	testing.SetRealm(testing.NewUserRealm(testAddress("host")))
	Create(cross(cur), 1, "Workshop", "Build something useful", "Tavern room", 1, 10, 200, 300, 400, "", HashCode(1, "welcome"))
	a := testAddress("a")
	b := testAddress("b")
	c := testAddress("c")
	for _, who := range []address{a, b, c} {
		testing.SetRealm(testing.NewUserRealm(who))
		stamp(110, 10)
		Join(cross(cur), 1)
	}
	testing.SetRealm(testing.NewUserRealm(a))
	stamp(150, 0)
	ba := balance(a)
	Withdraw(cross(cur), 1)
	equal(t, ba+10, balance(a))
	equal(t, "reserved", events[0].Entries[1].State)
	equal(t, "waitlist", events[0].Entries[2].State)
	testing.SetRealm(testing.NewUserRealm(c))
	stamp(150, 0)
	bc := balance(c)
	Withdraw(cross(cur), 1)
	equal(t, bc+10, balance(c))
	equal(t, "split", events[0].Rule)
	testing.SetRealm(testing.NewUserRealm(b))
	stamp(200, 0)
	equal(t, "withdrawal closed", revive(func() { Withdraw(cross(cur), 1) }))
	testing.SetRealm(testing.NewUserRealm(a))
	stamp(200, 10)
	equal(t, "registration closed", revive(func() { Join(cross(cur), 1) }))
}
func TestOrganizerAndNobodyAttends(cur realm, t *testing.T) {
	host := setup()
	testing.SetRealm(testing.NewUserRealm(host))
	Create(cross(cur), 1, "Workshop", "Build something useful", "Tavern room", 2, 7, 200, 300, 400, "organizer", HashCode(1, "welcome"))
	a := testAddress("a")
	b := testAddress("b")
	for _, who := range []address{a, b} {
		testing.SetRealm(testing.NewUserRealm(who))
		stamp(110, 7)
		Join(cross(cur), 1)
	}
	testing.SetRealm(testing.NewUserRealm(a))
	stamp(300, 0)
	CheckIn(cross(cur), 1, "welcome")
	testing.SetRealm(testing.NewUserRealm(b))
	stamp(400, 0)
	bh := balance(host)
	Settle(cross(cur), 1)
	equal(t, bh+7, balance(host))
	setup()
	testing.SetRealm(testing.NewUserRealm(testAddress("host")))
	Create(cross(cur), 1, "Workshop", "Build something useful", "Tavern room", 1, 9, 200, 300, 400, "split", HashCode(1, "welcome"))
	testing.SetRealm(testing.NewUserRealm(a))
	stamp(110, 9)
	Join(cross(cur), 1)
	testing.SetRealm(testing.NewUserRealm(b))
	stamp(400, 0)
	bh = balance(host)
	Settle(cross(cur), 1)
	equal(t, bh+9, balance(host))
}
func TestCheckInGuards(cur realm, t *testing.T) {
	setup()
	testing.SetRealm(testing.NewUserRealm(testAddress("host")))
	Create(cross(cur), 1, "Workshop", "Build something useful", "Tavern room", 1, 10, 200, 300, 400, "split", HashCode(1, "welcome"))
	a := testAddress("a")
	b := testAddress("b")
	testing.SetRealm(testing.NewUserRealm(a))
	stamp(110, 9)
	equal(t, "send exactly the published deposit", revive(func() { Join(cross(cur), 1) }))
	testing.SetRealm(testing.NewUserRealm(a))
	stamp(110, 10)
	Join(cross(cur), 1)
	equal(t, "already registered", revive(func() { Join(cross(cur), 1) }))
	testing.SetRealm(testing.NewUserRealm(b))
	stamp(110, 10)
	Join(cross(cur), 1)
	testing.SetRealm(testing.NewUserRealm(a))
	stamp(299, 0)
	equal(t, "outside check-in window", revive(func() { CheckIn(cross(cur), 1, "welcome") }))
	testing.SetRealm(testing.NewUserRealm(a))
	stamp(300, 0)
	equal(t, "incorrect check-in code", revive(func() { CheckIn(cross(cur), 1, "wrong") }))
	CheckIn(cross(cur), 1, "welcome")
	equal(t, "not an unchecked seat holder", revive(func() { CheckIn(cross(cur), 1, "welcome") }))
	testing.SetRealm(testing.NewUserRealm(b))
	stamp(300, 0)
	equal(t, "not an unchecked seat holder", revive(func() { CheckIn(cross(cur), 1, "welcome") }))
	testing.SetRealm(testing.NewUserRealm(a))
	stamp(400, 0)
	equal(t, "outside check-in window", revive(func() { CheckIn(cross(cur), 1, "welcome") }))
	testing.SetRealm(testing.NewUserRealm(a))
	stamp(399, 0)
	equal(t, "check-in has not ended", revive(func() { Settle(cross(cur), 1) }))
}
func TestCancel(cur realm, t *testing.T) {
	host := setup()
	testing.SetRealm(testing.NewUserRealm(host))
	Create(cross(cur), 1, "Workshop", "Build something useful", "Tavern room", 1, 11, 200, 300, 400, "split", HashCode(1, "welcome"))
	a := testAddress("a")
	b := testAddress("b")
	for _, who := range []address{a, b} {
		testing.SetRealm(testing.NewUserRealm(who))
		stamp(110, 11)
		Join(cross(cur), 1)
	}
	testing.SetRealm(testing.NewUserRealm(a))
	stamp(150, 0)
	equal(t, "only organizer can cancel", revive(func() { Cancel(cross(cur), 1) }))
	testing.SetRealm(testing.NewUserRealm(host))
	stamp(299, 0)
	ba := balance(a)
	bb := balance(b)
	Cancel(cross(cur), 1)
	equal(t, ba+11, balance(a))
	equal(t, bb+11, balance(b))
	equal(t, "event is closed", revive(func() { Cancel(cross(cur), 1) }))
	equal(t, "event is closed", revive(func() { Withdraw(cross(cur), 1) }))
	equal(t, "event is closed", revive(func() { CheckIn(cross(cur), 1, "welcome") }))
	equal(t, "event is closed", revive(func() { Settle(cross(cur), 1) }))
	testing.SetRealm(testing.NewUserRealm(a))
	stamp(150, 11)
	equal(t, "event is closed", revive(func() { Join(cross(cur), 1) }))
	setup()
	testing.SetRealm(testing.NewUserRealm(testAddress("host")))
	Create(cross(cur), 1, "Workshop", "Build something useful", "Tavern room", 1, 11, 200, 300, 400, "split", HashCode(1, "welcome"))
	testing.SetRealm(testing.NewUserRealm(host))
	stamp(300, 0)
	equal(t, "event already started", revive(func() { Cancel(cross(cur), 1) }))
}
func TestCreateValidation(cur realm, t *testing.T) {
	setup()
	testing.SetRealm(testing.NewUserRealm(testAddress("host")))
	equal(t, "event ID changed; recompute commitment", revive(func() { Create(cross(cur), 2, "x", "", "here", 1, 1, 200, 300, 400, "split", HashCode(2, "x")) }))
	equal(t, "invalid event text", revive(func() { Create(cross(cur), 1, "", "", "here", 1, 1, 200, 300, 400, "split", HashCode(1, "x")) }))
	for _, cap := range []int{0, 65} {
		equal(t, "invalid capacity or deposit", revive(func() { Create(cross(cur), 1, "x", "", "here", cap, 1, 200, 300, 400, "split", HashCode(1, "x")) }))
	}
	for _, dep := range []int64{0, 1000000001} {
		equal(t, "invalid capacity or deposit", revive(func() { Create(cross(cur), 1, "x", "", "here", 1, dep, 200, 300, 400, "split", HashCode(1, "x")) }))
	}
	for _, s := range [][3]int64{{100, 300, 400}, {300, 200, 400}, {200, 400, 400}} {
		equal(t, "invalid schedule", revive(func() { Create(cross(cur), 1, "x", "", "here", 1, 1, s[0], s[1], s[2], "split", HashCode(1, "x")) }))
	}
	equal(t, "invalid distribution rule", revive(func() { Create(cross(cur), 1, "x", "", "here", 1, 1, 200, 300, 400, "other", HashCode(1, "x")) }))
	equal(t, "invalid SHA256 commitment", revive(func() { Create(cross(cur), 1, "x", "", "here", 1, 1, 200, 300, 400, "split", "bad") }))
}

func testAddress(s string) address { return chain.PackageAddress("gno.land/r/test/" + s) }
func equal(t *testing.T, a, b any) {
	t.Helper()
	if a != b {
		t.Fatalf("expected %v, got %v", a, b)
	}
}
func truth(t *testing.T, v bool) {
	t.Helper()
	if !v {
		t.Fatal("condition failed")
	}
}

func stamp(n, send int64) {
	ctx := testing.GetContext()
	ctx.Time = time.Unix(n, 0)
	ctx.OriginSend = nil
	if send > 0 {
		ctx.OriginSend = chain.NewCoins(chain.NewCoin("ugnot", send))
	}
	testing.SetContext(ctx)
}
