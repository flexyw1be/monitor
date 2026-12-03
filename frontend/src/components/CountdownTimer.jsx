import React, { useEffect, useState } from 'react';
import dayjs from 'dayjs';

const TICK_MS = 10;
const ZERO_DISPLAY_MS = 3000;

function getTimeLeft(deadline) {
  const remaining = deadline - Date.now();
  return remaining > 0 ? Math.ceil(remaining / TICK_MS) * TICK_MS : 0;
}

function Countdown({
  deadline,
  className = 'timer-demo',
  fractionClassName = 'timer-ms',
  finishedDisplay,
}) {
  const [time, setTime] = useState(() => getTimeLeft(deadline));
  const [showDot, setShowDot] = useState(false);

  useEffect(() => {
    if (!Number.isFinite(deadline)) return;

    function scheduleTick() {
      const remaining = Math.max(0, deadline - Date.now());
      return setTimeout(tick, Math.min(TICK_MS, remaining));
    }

    function tick() {
      const remaining = getTimeLeft(deadline);
      setTime(remaining);
      timeout = remaining > 0
        ? scheduleTick()
        : setTimeout(() => setShowDot(true), ZERO_DISPLAY_MS);
    }

    let timeout = scheduleTick();
    return () => clearTimeout(timeout);
  }, [deadline]);

  if (showDot) {
    return finishedDisplay ?? <div className={className}>.</div>;
  }

  const hours = Math.floor(time / 3600000);
  const minutes = Math.floor((time % 3600000) / 60000);
  const seconds = Math.floor((time % 60000) / 1000);
  const hundredths = (time % 1000) / TICK_MS;

  const parts = [seconds];
  if (time >= 60000) parts.unshift(minutes);
  if (hours > 0) parts.unshift(hours);
  const timeString = parts.map((value) => String(value).padStart(2, '0')).join(':');

  return (
    <div className={className}>
      {timeString}
      {time < 1800000 && (
        <span className={fractionClassName}>.{String(hundredths).padStart(2, '0')}</span>
      )}
    </div>
  );
}

export default function CountdownTimer({ targetDate, ...displayProps }) {
  const deadline = targetDate ? dayjs(targetDate).valueOf() : NaN;
  return <Countdown key={deadline} deadline={deadline} {...displayProps} />;
}
