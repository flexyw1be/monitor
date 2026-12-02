import { useEffect, useState } from 'react';
import { getPulseStatisticsUrl } from '../config';

const REQUEST_TIMEOUT_MS = 10_000;

export default function useContestStatistics(pollIntervalMs) {
  const [snapshot, setSnapshot] = useState({ stats: null, status: 'loading' });

  useEffect(() => {
    let active = true;
    let request;
    let nextPoll;

    const poll = async () => {
      request = new AbortController();
      const deadline = setTimeout(() => request.abort(), REQUEST_TIMEOUT_MS);

      try {
        const response = await fetch(getPulseStatisticsUrl(), { signal: request.signal });
        if (!response.ok) throw new Error('Failed to load contest statistics');

        const { status, data } = await response.json();
        if (active) {
          setSnapshot(status === 'ok' && data
            ? { stats: data, status: 'ready' }
            : { stats: null, status: 'loading' });
        }
      } catch {
        if (active) {
          setSnapshot((previous) => previous.stats || previous.status === 'unavailable'
            ? previous
            : { stats: null, status: 'unavailable' });
        }
      } finally {
        clearTimeout(deadline);
        if (active) nextPoll = setTimeout(poll, pollIntervalMs);
      }
    };

    poll();
    return () => {
      active = false;
      request?.abort();
      clearTimeout(nextPoll);
    };
  }, [pollIntervalMs]);

  return snapshot;
}
