from sentinelai.services.knowledge import split_into_chunks


def test_split_into_chunks_returns_content() -> None:
    chunks = split_into_chunks("A " * 1600, chunk_size=300, overlap=30)
    assert len(chunks) > 1
    assert all(chunk.strip() for chunk in chunks)


def test_split_into_chunks_handles_empty_content() -> None:
    assert split_into_chunks("   ") == []


def test_split_into_chunks_preserves_short_content() -> None:
    assert split_into_chunks("short runbook text") == ["short runbook text"]
