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


def test_p1_preempts_and_pause():
    jobs = [job("r1", "writer", 3, "running"), job("r2", "analyst", 5, "running"), job("s", "community", 1), job("x", "researcher", 6)]
    assert [j["id"] for j in next_jobs(jobs, 2)] == ["s"]
    assert [j["id"] for j in next_jobs([job("x", "researcher", 6), job("s", "community", 1)], 2, paused=True)] == ["s"]


def test_default_capacity_is_four():
    jobs = [job(str(i), f"agent{i}", 5) for i in range(6)]
    assert len(next_jobs(jobs)) == 4
