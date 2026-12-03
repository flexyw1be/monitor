import './NewPage.css'
import React, { useRef } from 'react';
import dayjs from 'dayjs';
import CountdownTimer from '../components/CountdownTimer';

const formatTarget = (value) => {
  if (!value) return null;
  return value.replace(' ', 'T');
};

function NewPage({ staffData }) {
  const fallbackRef = useRef(dayjs().add(2, 'hour').format('YYYY-MM-DDTHH:mm:ss'));
  const targetDate = formatTarget(staffData?.timer_end_time) ?? fallbackRef.current;

  return (
    <div className="page newpage">
      <CountdownTimer
        targetDate={targetDate}
        finishedDisplay={<div><pre className="timer-demo dot-final"> .  </pre></div>}
      />
    </div>
  );
}

export default NewPage;
