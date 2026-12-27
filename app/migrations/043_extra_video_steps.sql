-- r17 (фикс r16): видео, которые владелец добавил через «+ Видео» к обычному уроку, помечаются body.extra = true.
-- Такое видео не входит в счёт «пройден» и не закрывает следующий урок «после предыдущего» (как памятка).
-- Шаги находим по журналу video_add (там записан id шага). Записи занятия (kind='record') не трогаем.
UPDATE steps SET body = json_set(body, '$.extra', json('true'))
 WHERE kind = 'video'
   AND id IN (SELECT CAST(json_extract(data, '$.step') AS INTEGER) FROM events
               WHERE kind = 'video_add' AND json_extract(data, '$.step') IS NOT NULL);
