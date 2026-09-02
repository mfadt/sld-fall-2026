#!/usr/bin/env python3
"""What does a bigger node cost? A calculator for the Plan B budget decision.

Standard library only. Prices are Oracle's published pay-as-you-go list prices as of
2026-09 (see docs/self-hosted-ai-kit-plan-b.md §1 for sources); pass --a1-ocpu etc. to
override when they change. Every number below is arithmetic on those rates — nothing
here reads your bill. Oracle's Cost Analysis page is the truth; this is the estimate you
check it against.

    python3 cost.py                              # the scenario table from the plan
    python3 cost.py a1 --ocpu 16 --gb 96         # one Ampere size, always on
    python3 cost.py a10 --hours-per-day 3        # one A10 GPU, three hours a day
    python3 cost.py a1 --ocpu 4 --gb 24 --free 2/12   # keep the Week 3 node if free is now 2/12
    python3 cost.py planc                        # Plan C: the no-Oracle pieces, per month

Model: cost = (compute $/hr × hours) + (disk $/GB-month × GB), minus the Always Free
allowance you assume still applies (--free 4/24 or 2/12, or 0/0 for none).
"""
import argparse

HOURS_PER_MONTH = 730          # Oracle bills per hour; a month is ≈ 730 hours
CREDIT = 300.0                 # the 30-day trial credit, in US dollars

PRICES = {
    "a1_ocpu_hr": 0.01,        # VM.Standard.A1.Flex, per OCPU-hour
    "a1_gb_hr": 0.0015,        # VM.Standard.A1.Flex, per GB-hour
    "a10_hr": 2.00,            # VM.GPU.A10.1: one NVIDIA A10 (24 GB), 15 OCPU, 240 GB, per hour
    "disk_gb_month": 0.0255 + 10 * 0.0017,   # block volume, Balanced (10 VPU): capacity + performance
}
FREE_DISK_GB = 200             # Always Free block storage, total


def a1_hourly(ocpu, gb, p=PRICES):
    return ocpu * p["a1_ocpu_hr"] + gb * p["a1_gb_hr"]


def disk_monthly(total_gb, p=PRICES):
    return max(0, total_gb - FREE_DISK_GB) * p["disk_gb_month"]


def scenario(kind, ocpu=0, gb=0, gpus=0, hours_per_day=24.0, days=30, disk_gb=145,
             free="4/24", p=PRICES):
    """Return (hourly_gross, hourly_net, monthly_net, credit_days) for one setup."""
    f_ocpu, f_gb = (float(x) for x in free.split("/"))
    if kind == "a1":
        gross = a1_hourly(ocpu, gb, p)
        allowance = a1_hourly(min(ocpu, f_ocpu), min(gb, f_gb), p)
    else:  # a10 — a separate paid instance; the free A1 node keeps running beside it
        gross = gpus * p["a10_hr"]
        allowance = 0.0
    net_hr = gross - allowance
    hours = hours_per_day * days
    monthly = net_hr * hours * (HOURS_PER_MONTH / (24 * days)) + disk_monthly(disk_gb, p)
    # "how long does $300 last at this burn rate?" — days, at the stated hours per day
    daily = net_hr * hours_per_day + disk_monthly(disk_gb, p) / 30
    credit_days = CREDIT / daily if daily > 0 else float("inf")
    return gross, net_hr, monthly, credit_days


def fmt_days(d):
    return "∞ (free)" if d == float("inf") else f"{d:.0f}"


def table(free):
    rows = [
        ("a1", dict(ocpu=2,  gb=12),  24, "the halved free tier, if that is what it is now"),
        ("a1", dict(ocpu=4,  gb=24),  24, "the Week 3 node as built"),
        ("a1", dict(ocpu=8,  gb=48),  24, "twice the bench: 14B comfortably, 30B-A3B with room"),
        ("a1", dict(ocpu=8,  gb=96),  24, "memory-heavy: 70B at Q4, or a 120B MoE, slowly"),
        ("a1", dict(ocpu=16, gb=96),  24, "the big bench: all of the above, faster"),
        ("a1", dict(ocpu=24, gb=144), 24, "past the credit: shown so the wall is visible"),
        ("a10", dict(gpus=1),         24, "one A10 GPU, always on"),
        ("a10", dict(gpus=1),          3, "one A10 GPU, three hours a day"),
        ("a10", dict(gpus=1),          1, "one A10 GPU, one hour a day"),
    ]
    print(f"Assuming the Always Free allowance is {free} (OCPU/GB), {HOURS_PER_MONTH} h/month, "
          f"boot volume 145 GB (inside the free 200 GB).\n")
    print("| Setup | Hours/day | $/hour gross | $/hour you pay | $/month | Days the $300 lasts | Why |")
    print("|---|---|---|---|---|---|---|")
    for kind, kw, hpd, why in rows:
        g, n, m, d = scenario(kind, hours_per_day=hpd, free=free, **kw)
        name = f"A1 {kw['ocpu']} OCPU / {kw['gb']} GB" if kind == "a1" else f"VM.GPU.A10.1 ×{kw['gpus']}"
        print(f"| {name} | {hpd:g} | {g:.3f} | {n:.3f} | {m:,.2f} | {fmt_days(d)} | {why} |")


# ---- Plan C (docs/self-hosted-ai-kit-plan-c.md) -------------------------------------
# Per-month figures for the no-Oracle pieces. Same caveat: list prices as reported
# 2026-09; MEASURE before publishing. EUR figures are left in EUR on purpose.
PLAN_C = [
    # piece,                     free part,                         after the free part,   arm64
    ("Copilot Student",          "free while a student",            "≈ US$10/mo (Copilot Pro)", "—"),
    ("GitHub Models API",        "rate-limited, indefinitely",      "per token beyond limits", "—"),
    ("Model on a Raspberry Pi 5", "the device you own",             f"≈ US${6/1000*24*30*0.25:.2f}/mo electricity (6 W @ $0.25/kWh)", "yes"),
    ("Cloudflare Tunnel + Access", "free, ≤ 50 users",              "free", "—"),
    ("Domain (pack)",            "year one",                        "≈ US$10–20/yr", "—"),
    ("Hetzner CAX11 2c/4GB",     "none",                            "≈ €3.99 + €0.50 IPv4", "yes"),
    ("Hetzner CAX21 4c/8GB",     "none",                            "≈ €7.99 + €0.50 IPv4", "yes"),
    ("Hetzner CAX31 8c/16GB",    "none",                            "≈ €15.99 + €0.50 IPv4", "yes"),
    ("Hetzner CAX41 16c/32GB",   "none",                            "≈ €31.49 + €0.50 IPv4", "yes"),
    ("Azure B2pls_v2 2c/4GB",    f"≈ {100/(0.0304*HOURS_PER_MONTH):.1f} months always-on from US$100/yr",
                                                                    f"≈ US${0.0304*HOURS_PER_MONTH:.2f}/mo", "yes"),
    ("Codespaces 4-core/16GB",   "45 h/mo (180 core-hours)",        "US$0.36/h beyond", "no"),
    ("Kaggle / Colab GPU",       "30 h/wk / variable",              "Colab Pro ≈ US$10/mo", "no"),
]


def plan_c_table():
    print("Plan C pieces, per month. Prices as reported 2026-09 — MEASURE before publishing.\n")
    print("| Piece | Free part | After the free part | arm64? |\n|---|---|---|---|")
    for piece, free, after, arm in PLAN_C:
        print(f"| {piece} | {free} | {after} | {arm} |")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("kind", nargs="?", choices=["a1", "a10", "planc"],
                    help="omit to print the Plan A/B scenario table; 'planc' prints the Plan C table")
    ap.add_argument("--ocpu", type=float, default=4)
    ap.add_argument("--gb", type=float, default=24)
    ap.add_argument("--gpus", type=int, default=1)
    ap.add_argument("--hours-per-day", type=float, default=24)
    ap.add_argument("--days", type=int, default=30)
    ap.add_argument("--disk-gb", type=float, default=145, help="total block storage; first 200 GB free")
    ap.add_argument("--free", default="4/24", help="Always Free A1 allowance you assume: 4/24, 2/12, or 0/0")
    ap.add_argument("--a1-ocpu", type=float, help="override $/OCPU-hour")
    ap.add_argument("--a1-gb", type=float, help="override $/GB-hour")
    ap.add_argument("--a10", type=float, help="override $/hour for VM.GPU.A10.1")
    a = ap.parse_args()

    p = dict(PRICES)
    if a.a1_ocpu is not None: p["a1_ocpu_hr"] = a.a1_ocpu
    if a.a1_gb is not None: p["a1_gb_hr"] = a.a1_gb
    if a.a10 is not None: p["a10_hr"] = a.a10

    if a.kind is None:
        table(a.free)
        return
    if a.kind == "planc":
        plan_c_table()
        return
    g, n, m, d = scenario(a.kind, ocpu=a.ocpu, gb=a.gb, gpus=a.gpus, hours_per_day=a.hours_per_day,
                          days=a.days, disk_gb=a.disk_gb, free=a.free, p=p)
    what = f"A1 {a.ocpu:g} OCPU / {a.gb:g} GB" if a.kind == "a1" else f"VM.GPU.A10.1 ×{a.gpus}"
    print(f"{what}, {a.hours_per_day:g} h/day, {a.days} days, {a.disk_gb:g} GB disk, free allowance {a.free}")
    print(f"  compute  : ${g:.3f}/hour gross, ${n:.3f}/hour after the free allowance")
    print(f"  disk     : ${disk_monthly(a.disk_gb, p):.2f}/month beyond the free 200 GB")
    print(f"  month    : ${m:,.2f}")
    print(f"  the $300 : lasts about {fmt_days(d)} days at this rate")


if __name__ == "__main__":
    main()
