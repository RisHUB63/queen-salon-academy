<?php
declare(strict_types=1);
require __DIR__ . '/lib.php';

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    json_out(405, ['ok' => false, 'error' => 'Method not allowed']);
    exit;
}

$ip = $_SERVER['REMOTE_ADDR'] ?? 'unknown';
if (rate_limited($ip)) {
    json_out(429, ['ok' => false, 'error' => 'Too many requests. Please call us instead.']);
    exit;
}

$raw = file_get_contents('php://input', false, null, 0, 10000);
$d = json_decode($raw ?: '', true);
if (!is_array($d)) { json_out(400, ['ok' => false, 'error' => 'Bad request.']); exit; }

if (!empty($d['website'])) { json_out(200, ['ok' => true]); exit; } // honeypot: pretend success

const SERVICES = ['Makeup', 'Skin Care', 'Waxing', 'Home visit'];
const PURPOSES = ['Internship', 'Work with us', 'Learning course'];
$type = (($d['type'] ?? '') === 'learning') ? 'learning' : 'service';
$clean = ['type' => $type];
foreach (['name', 'phone', 'notes'] as $k) {
    $clean[$k] = mb_substr(trim((string) ($d[$k] ?? '')), 0, $k === 'notes' ? 1000 : 300);
}
if (mb_strlen($clean['name']) < 2) { json_out(400, ['ok' => false, 'error' => 'Please enter your name.']); exit; }
if (!preg_match('/^\+?[0-9 \-]{10,15}$/', $clean['phone'])) { json_out(400, ['ok' => false, 'error' => 'Please enter a valid phone number.']); exit; }

if ($type === 'learning') {
    $clean['service'] = trim((string) ($d['purpose'] ?? ''));
    $clean['date'] = '';
    if (!in_array($clean['service'], PURPOSES, true)) { json_out(400, ['ok' => false, 'error' => 'Please choose what you are looking for.']); exit; }
} else {
    $clean['service'] = trim((string) ($d['service'] ?? ''));
    $clean['date'] = trim((string) ($d['date'] ?? ''));
    if (!in_array($clean['service'], SERVICES, true)) { json_out(400, ['ok' => false, 'error' => 'Please choose a service.']); exit; }
    if ($clean['date'] !== '' && !preg_match('/^\d{4}-\d{2}-\d{2}$/', $clean['date'])) { json_out(400, ['ok' => false, 'error' => 'Please choose a valid date.']); exit; }
}

$clean['created_at'] = date('Y-m-d\TH:i:s');
$clean['id'] = bin2hex(random_bytes(4));
$clean['status'] = 'new';
rows_append('bookings', $clean);

json_out(200, ['ok' => true]);
// Reply to the customer first, then notify the owner so the form never feels slow.
if (function_exists('fastcgi_finish_request')) { fastcgi_finish_request(); }
notify_owner($clean);
