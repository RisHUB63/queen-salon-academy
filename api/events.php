<?php
declare(strict_types=1);
require __DIR__ . '/lib.php';
// Public list of events. Never exposes registrations or contact details.
if ($_SERVER['REQUEST_METHOD'] !== 'GET') { json_out(405, ['ok' => false]); exit; }
$today = date('Y-m-d');
$taken = [];
foreach (rows_read('registrations') as $r) { $k = $r['event_id'] ?? ''; $taken[$k] = ($taken[$k] ?? 0) + (int) ($r['seats'] ?? 1); }
$up = []; $past = [];
foreach (rows_read('events') as $e) {
    $seats = (int) ($e['seats'] ?? 0);
    $out = ['id' => $e['id'], 'title' => $e['title'], 'type' => $e['type'], 'date' => $e['date'], 'time' => $e['time'] ?? '',
            'place' => $e['place'], 'fee' => $e['fee'] ?? '', 'description' => $e['description'] ?? '',
            'seats' => $seats, 'left' => $seats > 0 ? max(0, $seats - ($taken[$e['id']] ?? 0)) : null];
    if ($e['date'] >= $today) { $up[] = $out; } else { $past[] = ['title' => $e['title'], 'type' => $e['type'], 'date' => $e['date'], 'place' => $e['place']]; }
}
usort($up, fn($a, $b) => strcmp($a['date'], $b['date']));
usort($past, fn($a, $b) => strcmp($b['date'], $a['date']));
json_out(200, ['ok' => true, 'upcoming' => $up, 'past' => array_slice($past, 0, 6)]);
