import { useState, useEffect, useCallback, useRef } from 'react';
import './MetricsPage.css';
import useContestStatistics from '../hooks/useContestStatistics';

const SLIDE_INTERVAL_MS = 5500;
const pad = (number) => String(number).padStart(2, '0');

function formatDuration(seconds) {
  const units = [['hour', 3600], ['minute', 60], ['second', 1]];
  const parts = [];

  for (const [unit, unitSeconds] of units) {
    const amount = Math.floor(seconds / unitSeconds);
    seconds %= unitSeconds;
    if (amount > 0) {
      parts.push(new Intl.NumberFormat('ru', { style: 'unit', unit, unitDisplay: 'long' }).format(amount));
    }
  }

  return parts.join(' ');
}

function contestSlides(stats) {
  const {
    totalSubmissions, firstAccepted, totalParticipants, contestDurationSeconds,
    highestAcceptanceProblem, maxFailedTest, verdicts, topLanguage, problemsSolved,
    mostPopularProblem, totalTeams,
  } = stats;

  return [
    totalSubmissions != null && {
      category: 'РЕШЕНИЯ',
      number: totalSubmissions,
      label: 'решений отправлено',
      quote: 'Каждая попытка — шаг к Accepted.',
    },
    firstAccepted && {
      category: 'ПЕРВОЕ РЕШЕНИЕ',
      number: `Задача ${firstAccepted.problemIndex}`,
      label: firstAccepted.teamName
        ? `команда «${firstAccepted.teamName}» открыла контест`
        : 'первая успешно сданная задача',
      quote: 'Первая успешная сдача в этом туре соревнований.',
    },
    totalParticipants != null && {
      category: 'УЧАСТНИКИ',
      number: totalParticipants,
      label: 'участников в таблице контеста',
      quote: 'Сборные команды программистов региона.',
    },
    {
      category: 'ПИТАНИЕ',
      number: '112',
      label: 'кусков пиццы съедено',
      quote: 'Топливо для решения сложнейших алгоритмов и структур данных.',
    },
    contestDurationSeconds > 0 && {
      category: 'МАРАФОН',
      number: '5 часов',
      label: 'длилась упорная борьба за победу',
      quote: '300 минут непрерывного мозгового штурма и оптимизации кода.',
    },
    highestAcceptanceProblem && {
      category: 'РЕШАЕМОСТЬ',
      number: `Задача ${highestAcceptanceProblem.index}`,
      label: `наибольшая доля Accepted (${highestAcceptanceProblem.submissionAcceptRate}%)`,
      quote: 'Задача с наибольшей долей успешных попыток среди проверенных.',
    },
    maxFailedTest != null && {
      category: 'ТЕСТЫ',
      number: maxFailedTest,
      label: 'наибольший номер теста, на котором отклонили решение',
      quote: 'Беспощадные скрытые краевые стресс-тесты от жюри контеста.',
    },
    (verdicts?.accepted > 0 || verdicts?.rejected > 0) && {
      category: 'ТОЧНОСТЬ',
      number: `${verdicts.acceptedPercentage}%`,
      label: 'успешных попыток (Accepted)',
      quote: 'Чистота алгоритмической мысли и точность реализации.',
    },
    topLanguage && {
      category: 'ЯЗЫКИ',
      number: topLanguage.name,
      label: `лидер среди языков (${topLanguage.percentage}%)`,
      quote: 'Выбор участников олимпиады на этом туре.',
    },
    problemsSolved != null && {
      category: 'РЕЗУЛЬТАТЫ',
      number: problemsSolved,
      label: 'задач сдано суммарно командами',
      quote: 'ХакИТ • 5 декабря 2026 г.',
    },
    mostPopularProblem && {
      category: 'ЗАДАЧИ',
      number: `Задача ${mostPopularProblem.index}`,
      label: totalTeams > 0
        ? `самая популярная задача (${mostPopularProblem.solveRate}% команд сдали)`
        : 'самая популярная задача по числу отправок',
      quote: 'Главная арена битвы за первые баллы в контесте.',
    },
    (totalTeams > 0 || totalParticipants === 0) && {
      category: 'КОНТЕСТ',
      number: totalTeams,
      label: 'команд соревнуются за кубок',
      quote: 'ХакИТ 2026 • Национальный исследовательский ТПУ',
    },
  ].filter(Boolean);
}

function MetricsPage() {
  const { stats, status } = useContestStatistics(3000);
  const [selectedCategory, setSelectedCategory] = useState(null);
  const [isTransitioning, setIsTransitioning] = useState(false);
  const transitionTimeoutRef = useRef(null);
  const slides = stats ? contestSlides(stats) : [];
  const current = slides.find((slide) => slide.category === selectedCategory) ?? slides[0];
  const slideIndex = slides.indexOf(current);
  const nextCategory = slides.length > 1 ? slides[(slideIndex + 1) % slides.length].category : null;

  const goToSlide = useCallback((category) => {
    setIsTransitioning(true);
    clearTimeout(transitionTimeoutRef.current);
    transitionTimeoutRef.current = setTimeout(() => {
      setSelectedCategory(category);
      setIsTransitioning(false);
    }, 320);
  }, []);

  useEffect(() => {
    if (!nextCategory) return;
    const timer = setTimeout(() => goToSlide(nextCategory), SLIDE_INTERVAL_MS);
    return () => clearTimeout(timer);
  }, [nextCategory, goToSlide]);

  useEffect(() => () => clearTimeout(transitionTimeoutRef.current), []);

  const fadeClass = isTransitioning ? 'metricspage__fade--out' : 'metricspage__fade--in';

  return (
    <div
      className="page metricspage"
      onClick={() => {
        if (nextCategory && !isTransitioning) goToSlide(nextCategory);
      }}
    >
      <div className="metricspage__container">
        <header className="metricspage__header">
          <div className="metricspage__brand">ХакИТ</div>
          <div className={`metricspage__category ${fadeClass}`}>{current?.category}</div>
        </header>

        <div className="metricspage__divider" />

        {current ? (
          <>
            <div className="metricspage__tag-row">
              <span className={`metricspage__tag ${fadeClass}`}>{pad(slideIndex + 1)} / ФАКТ</span>
            </div>

            <main className={`metricspage__center ${fadeClass}`}>
              <div className="metricspage__number">{current.number}</div>
              <div className="metricspage__label">{current.label}</div>
            </main>

            <div className="metricspage__divider" />

            <footer className="metricspage__footer">
              <div className="metricspage__footer-left">
                {current.quote && <div className={`metricspage__quote ${fadeClass}`}>{current.quote}</div>}
                <div className="metricspage__pagination-dashes">
                  {slides.map(({ category }, idx) => (
                    <button
                      key={category}
                      type="button"
                      onClick={(event) => {
                        event.stopPropagation();
                        if (!isTransitioning && idx !== slideIndex) goToSlide(category);
                      }}
                      className={`metricspage__dash ${idx === slideIndex ? 'metricspage__dash--active' : ''}`}
                      aria-label={category}
                    />
                  ))}
                </div>
              </div>
              <div className={`metricspage__counter ${fadeClass}`}>
                {pad(slideIndex + 1)} / {pad(slides.length)}
              </div>
            </footer>
          </>
        ) : (
          <main className="metricspage__center" role="status">
            <div className="metricspage__label">
              {status === 'unavailable' ? 'Статистика временно недоступна' : 'Ожидаем статистику контеста'}
            </div>
          </main>
        )}
      </div>
    </div>
  );
}

export default MetricsPage;
