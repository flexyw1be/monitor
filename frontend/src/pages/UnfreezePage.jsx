import './UnfreezePage.css';

export default function UnfreezePage() {
  return (
    <div className="page unfreeze">
      <iframe
        className="unfreeze-standings"
        src="/s4ris/index.html"
        title="Разморозка таблицы результатов"
        onLoad={(event) => event.currentTarget.focus()}
      />
    </div>
  );
}
