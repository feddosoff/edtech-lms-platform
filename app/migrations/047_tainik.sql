-- Тайник: ключи за учёбу (источники уникальны на ученика, идемпотентно), открытия с нонсом (защита от повтора),
-- новые слоты экипировки: шарф, фон карты, значок. Монеты не участвуют.
CREATE TABLE tainik_grants (
  id       INTEGER PRIMARY KEY,
  user_id  INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  source   TEXT NOT NULL,
  at       TEXT NOT NULL DEFAULT (datetime('now')),
  UNIQUE (user_id, source)
);

CREATE TABLE tainik_opens (
  id       INTEGER PRIMARY KEY,
  user_id  INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  nonce    TEXT NOT NULL,
  item     TEXT NOT NULL,
  rarity   TEXT NOT NULL,
  day      TEXT NOT NULL,
  at       TEXT NOT NULL DEFAULT (datetime('now')),
  UNIQUE (user_id, nonce)
);
CREATE INDEX tainik_opens_day ON tainik_opens (user_id, day);

-- Источники, которые уже были до появления Тайника: ключа за них не выдаём (ни при первой проверке, ни при повторе,
-- например done:false → done:true). Заполняется ниже по истории ученика.
CREATE TABLE tainik_seen (
  user_id  INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  source   TEXT NOT NULL,
  PRIMARY KEY (user_id, source)
);

-- Уроки, пройденные до миграции: та же проверка, что в course_tree (шаги и ДЗ засчитаны, n_steps > 0).
INSERT OR IGNORE INTO tainik_seen(user_id, source)
SELECT x.uid, 'lesson:' || x.lid FROM (
  SELECT c.uid, c.lid,
    (SELECT COUNT(*) FROM steps s WHERE s.lesson_id=c.lid AND s.kind<>'exercise'
       AND NOT (s.kind='file' AND json_extract(s.body, '$.pamyatka') IS NOT NULL)
       AND (COALESCE(json_extract(s.body, '$.extra'), 0) = 0 OR NOT EXISTS (SELECT 1 FROM steps r WHERE r.lesson_id=c.lid
            AND NOT (r.kind='file' AND json_extract(r.body, '$.pamyatka') IS NOT NULL) AND COALESCE(json_extract(r.body, '$.extra'), 0) = 0)))
    + (SELECT COUNT(*) > 0 FROM steps s WHERE s.lesson_id=c.lid AND s.kind='exercise') AS n_steps,
    (SELECT COUNT(*) FROM steps s JOIN progress p ON p.step_id=s.id
       WHERE s.lesson_id=c.lid AND p.student_id=c.uid AND p.done=1 AND s.kind<>'exercise'
       AND NOT (s.kind='file' AND json_extract(s.body, '$.pamyatka') IS NOT NULL)
       AND (COALESCE(json_extract(s.body, '$.extra'), 0) = 0 OR NOT EXISTS (SELECT 1 FROM steps r WHERE r.lesson_id=c.lid
            AND NOT (r.kind='file' AND json_extract(r.body, '$.pamyatka') IS NOT NULL) AND COALESCE(json_extract(r.body, '$.extra'), 0) = 0)))
    + (SELECT COUNT(*) FROM hw_submissions h WHERE h.lesson_id=c.lid AND h.student_id=c.uid AND h.status='checked') AS n_done
  FROM (SELECT DISTINCT p.student_id AS uid, s.lesson_id AS lid FROM progress p JOIN steps s ON s.id=p.step_id
        WHERE p.done=1
        UNION
        SELECT DISTINCT h.student_id, h.lesson_id FROM hw_submissions h WHERE h.status='checked') c
) x WHERE x.n_steps > 0 AND x.n_done = x.n_steps;

-- Отметки серии (каждые 5 учебных дней подряд), уже достигнутые до миграции: тот же расчёт, что quest.streak.
INSERT OR IGNORE INTO tainik_seen(user_id, source)
SELECT user_id, 'streak:' || day FROM (
  SELECT user_id, day, ROW_NUMBER() OVER (PARTITION BY user_id, grp ORDER BY day) AS pos FROM (
    SELECT user_id, day, julianday(day) - ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY day) AS grp FROM (
      SELECT DISTINCT user_id, date(at, '+3 hours') AS day FROM game_ledger
       WHERE delta > 0 AND reason IN ('task', 'daily', 'step', 'hw')))
) WHERE pos % 5 = 0;

-- Победы над стражами, уже награждённые (строки журнала boss:): ключ за них не выдаётся. Догадок по черновикам
-- ответов нет: страж без строки журнала после миграции награждается при настоящем решении (один раз).
INSERT OR IGNORE INTO tainik_seen(user_id, source)
SELECT user_id, ref FROM game_ledger WHERE ref LIKE 'boss:%';

ALTER TABLE game_profile ADD COLUMN scarf TEXT;
ALTER TABLE game_profile ADD COLUMN mapbg TEXT;
ALTER TABLE game_profile ADD COLUMN badge TEXT;
