<?php
declare(strict_types=1);
require __DIR__ . '/lib.php';

if ($_SERVER['REQUEST_METHOD'] !== 'POST') { json_out(405, ['ok' => false, 'error' => 'Method not allowed']); exit; }
$ip = $_SERVER['REMOTE_ADDR'] ?? 'unknown';
if (rate_limited($ip)) { json_out(429, ['ok' => false, 'error' => 'Too many requests. Please call us instead.']); exit; }

$d = json_decode(file_get_contents('php://input', false, null, 0, 4000) ?: '', true);
if (!is_array($d)) { json_out(400, ['ok' => false, 'error' => 'Bad request.']); exit; }
if (!empty($d['website'])) { json_out(200, ['ok' => true]); exit; } // honeypot

$name = mb_substr(trim((string) ($d['name'] ?? '')), 0, 120);
$phone = mb_substr(trim((string) ($d['phone'] ?? '')), 0, 20);
$seats = max(1, min(10, (int) ($d['seats'] ?? 1)));
if (mb_strlen($name) < 2) { json_out(400, ['ok' => false, 'error' => 'Please enter your name.']); exit; }
if (!preg_match('/^\+?[0-9 \-]{10,15}$/', $phone)) { json_out(400, ['ok' => false, 'error' => 'Please enter a valid phone number.']); exit; }

$event = null;
foreach (rows_read('events') as $e) { if (($e['id'] ?? '') === (string) ($d['event_id'] ?? '')) { $event = $e; } }
if (!$event || $event['date'] < date('Y-m-d')) { json_out(404, ['ok' => false, 'error' => 'This event is no longer open for registration.']); exit; }

$digits = preg_replace('/\D+/', '', $phone);
foreach (rows_read('registrations') as $r) {
    if (($r['event_id'] ?? '') === $event['id'] && preg_replace('/\D+/', '', (string) ($r['phone'] ?? '')) === $digits) {
        json_out(200, ['ok' => true, 'already' => true]); exit; // same number twice: no duplicate
    }
}
$total = (int) ($event['seats'] ?? 0);
$left = $total > 0 ? $total - seats_taken($event['id']) : null;
if ($left !== null && $seats > $left) {
    json_out(409, ['ok' => false, 'error' => $left > 0 ? "Only $left seat" . ($left > 1 ? 's' : '') . ' left.' : 'Sorry, this event is full.']); exit;
}

$row = ['id' => bin2hex(random_bytes(4)), 'event_id' => $event['id'], 'event_title' => $event['title'],
        'name' => $name, 'phone' => $phone, 'seats' => $seats, 'created_at' => date('Y-m-d\TH:i:s')];
rows_append('registrations', $row);
json_out(200, ['ok' => true]);

if (function_exists('fastcgi_finish_request')) { fastcgi_finish_request(); }
if (strlen($digits) === 10) { $digits = '91' . $digits; }
$after = $left !== null ? ' (seats left: ' . ($left - $seats) . ')' : '';
notify_owner(['name' => $name, 'raw' => "New event registration - Queen's Salon & Academy\nEvent: {$event['title']} on {$event['date']}\n"
    . "Name: $name\nPhone: $phone\nWhatsApp: https://wa.me/$digits\nSeats: $seats$after"]);
