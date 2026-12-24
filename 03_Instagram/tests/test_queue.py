from smm.queue import next_jobs


def job(i, agent, p, status="queued", ih=None, lh=None):
    return {"id": i, "agent": agent, "priority": p, "status": status, "input_hash": ih, "last_hash": lh}


def test_priority_and_capacity():
    jobs = [job("a", "researcher", 6), job("b", "writer", 3), job("c", "community", 4)]
    assert [j["id"] for j in next_jobs(jobs, 2)] == ["b", "c"]


def test_unchanged_input_skipped():
    assert next_jobs([job("a", "analyst", 5, ih="h1", lh="h1")]) == []


def test_one_job_per_agent_and_running_counts():
    jobs = [job("r", "writer", 3, status="running"), job("b", "writer", 3), job("c", "analyst", 5), job("d", "researcher", 6)]
    assert [j["id"] for j in next_jobs(jobs, 2)] == ["c"]


def test_p1_preempts_and_pause_skips_only_sending():
    jobs = [job("r1", "writer", 3, "running"), job("r2", "analyst", 5, "running"), job("s", "community", 1), job("x", "researcher", 6)]
    assert [j["id"] for j in next_jobs(jobs, 2)] == ["s"]
    send = dict(job("p", "python-publish", 2), sending=True)
    assert [j["id"] for j in next_jobs([job("x", "researcher", 6), send], 2, paused=True)] == ["x"]


def test_rank_puts_first_runs_before_routine_jobs():
    a, b = dict(job("a-news", "researcher", 6), rank=1), dict(job("z-research", "researcher", 6), rank=0)
    assert [j["id"] for j in next_jobs([a, b], 3)] == ["z-research"]


def test_default_capacity_is_four():
    jobs = [job(str(i), f"agent{i}", 5) for i in range(6)]
    assert len(next_jobs(jobs)) == 4
