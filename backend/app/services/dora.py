from datetime import datetime
from statistics import median


def hours(start, end):
    return (end - start).total_seconds() / 3600


def middle(values):
    return round(median(values), 2) if values else None


def share(part, whole):
    return round(part / whole, 3) if whole else None


def calculate(deployments, incidents, days, since):
    """deployments: all production ones; only those after `since` are counted."""
    ordered = sorted(deployments, key=lambda d: d.deployed_at)
    window = [d for d in ordered if d.deployed_at >= since]
    good = [d for d in window if d.status == "success"]

    caused = {}
    for item in incidents:
        caused.setdefault(item.deployment_id, []).append(item)

    seen, lead = set(), []
    for d in ordered:
        if d.status != "success":
            continue
        changes = d.changes or [{"commit_sha": d.commit_sha,
                                 "committed_at": d.committed_at.isoformat()}]
        for change in changes:
            key = (d.service, change["commit_sha"])
            if key not in seen and d.deployed_at >= since:
                committed = datetime.fromisoformat(change["committed_at"])
                lead.append(hours(committed, d.deployed_at))
            seen.add(key)

    failed, recovery, unrecovered = 0, [], 0
    for d in window:
        linked = caused.get(d.id, [])
        if d.status != "failed" and not linked:
            continue
        failed += 1
        if linked:
            done = [i.resolved_at for i in linked]
            end = None if None in done else max(done)
        else:
            end = next((n.deployed_at for n in ordered
                        if n.service == d.service and n.status == "success"
                        and n.deployed_at > d.deployed_at), None)
        if end is None:
            unrecovered += 1
        else:
            recovery.append(hours(d.deployed_at, end))

    return {
        "days": days,
        "deployments": len(window),
        "deployments_per_day": round(len(good) / days, 2),
        "change_lead_time_hours": middle(lead),
        "failed_deployment_recovery_hours": middle(recovery),
        "unrecovered_failures": unrecovered,
        "change_fail_rate": share(failed, len(window)),
        "rework_rate": share(sum(d.is_rework for d in window), len(window)),
    }
