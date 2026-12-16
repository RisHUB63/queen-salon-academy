<?php
// Shared helpers: config, storage (flat files guarded against direct download), notifications.
declare(strict_types=1);
date_default_timezone_set('Asia/Kolkata');
ini_set('display_errors', '0'); // never leak PHP notices into JSON/pages; errors go to the server log

const GUARD = "<?php http_response_code(403); exit; ?>\n"; // first line of every data file

// <account>/domains/<site>/private, one level above public_html. Not reachable from the web.
function private_dir(): string {
    return dirname(__DIR__, 2) . '/private';
}

function cfg(string $key, string $default = ''): string {
    static $c = null;
    if ($c === null) {
        // Preferred: a folder above the website folder, so a deploy can never delete secrets or data.
        $f = private_dir() . '/config.php';
        if (!@is_file($f)) { $f = __DIR__ . '/config.php'; } // older location
        $c = @is_file($f) ? (array) require $f : [];
    }
    return (string) ($c[$key] ?? $default);
}

function json_out(int $code, array $body): void {
    http_response_code($code);
    header('Content-Type: application/json; charset=utf-8');
    header('Cache-Control: no-store');
    echo json_encode($body, JSON_UNESCAPED_UNICODE);
}

function data_file(string $name): string {
    $dir = private_dir() . '/data';
    if (!@is_dir($dir)) { @mkdir($dir, 0750, true); }
    if (!@is_dir($dir) || !@is_writable($dir)) { // fall back to the older in-site folder
        $dir = __DIR__ . '/data';
        if (!is_dir($dir)) { @mkdir($dir, 0750, true); }
    }
    return "$dir/$name.php";
}

function rows_read(string $name): array {
    $f = data_file($name);
    if (!is_file($f)) { return []; }
    $fh = fopen($f, 'r');
    flock($fh, LOCK_SH);
    $lines = [];
    fgets($fh); // skip guard line
    while (($line = fgets($fh)) !== false) {
        $line = trim($line);
        if ($line !== '') { $r = json_decode($line, true); if (is_array($r)) { $lines[] = $r; } }
    }
    flock($fh, LOCK_UN);
    fclose($fh);
    return $lines;
}

function rows_append(string $name, array $row): void {
    $f = data_file($name);
    $new = !is_file($f);
    $fh = fopen($f, 'a');
    flock($fh, LOCK_EX);
    if ($new || filesize($f) === 0) { fwrite($fh, GUARD); }
    fwrite($fh, json_encode($row, JSON_UNESCAPED_UNICODE) . "\n");
    flock($fh, LOCK_UN);
    fclose($fh);
}

function rows_replace(string $name, array $rows): void {
    $f = data_file($name);
    $lock = fopen($f . '.lock', 'c');
    flock($lock, LOCK_EX);
    $tmp = $f . '.tmp';
    $out = GUARD;
    foreach ($rows as $r) { $out .= json_encode($r, JSON_UNESCAPED_UNICODE) . "\n"; }
    file_put_contents($tmp, $out);
    rename($tmp, $f);
    flock($lock, LOCK_UN);
    fclose($lock);
}

function rate_limited(string $ip, int $max = 5, int $window = 600): bool {
    $now = time();
    $recent = array_values(array_filter(rows_read('rate'), fn($r) => ($r['t'] ?? 0) > $now - $window));
    $mine = count(array_filter($recent, fn($r) => ($r['ip'] ?? '') === $ip));
    if ($mine >= $max) { return true; }
    $recent[] = ['ip' => $ip, 't' => $now];
    rows_replace('rate', $recent);
    return false;
}

function http_post(string $url, array|string $body, array $headers = []): bool {
    $ch = curl_init($url);
    curl_setopt_array($ch, [
        CURLOPT_POST => true, CURLOPT_POSTFIELDS => $body, CURLOPT_HTTPHEADER => $headers,
        CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 8, CURLOPT_CONNECTTIMEOUT => 5,
    ]);
    curl_exec($ch);
    $code = (int) curl_getinfo($ch, CURLINFO_HTTP_CODE);
    return $code >= 200 && $code < 300;
}

function booking_message(array $b): string {
    if (isset($b['raw'])) { return (string) $b['raw']; } // pre-written text (event posts, registrations)
    $notes = ($b['notes'] ?? '') !== '' ? $b['notes'] : '-';
    $digits = preg_replace('/\D+/', '', $b['phone'] ?? '');
    if (strlen($digits) === 10) { $digits = '91' . $digits; }
    $who = "Name: {$b['name']}\nPhone: {$b['phone']}\nWhatsApp: https://wa.me/$digits\n";
    if (($b['type'] ?? '') === 'learning') {
        return "New learning / internship enquiry - Queen's Salon & Academy\n" . $who
            . "Purpose: {$b['service']}\nNotes: $notes\nPlease call the candidate.";
    }
    $date = ($b['date'] ?? '') !== '' ? $b['date'] : 'not given';
    return "New service enquiry - Queen's Salon & Academy\n" . $who
        . "Service: {$b['service']}\nPreferred date: $date\nNotes: $notes\nPlease contact the customer to confirm.";
}

// Sends through every channel configured in config.php. A failing channel never loses the booking.
function notify_owner(array $b): array {
    $msg = booking_message($b);
    $sent = [];

    if (cfg('telegram_bot_token') && cfg('telegram_chat_id')) {
        // telegram_chat_id may hold several ids separated by commas (owner, partner, team group).
        foreach (array_filter(array_map('trim', explode(',', (string) cfg('telegram_chat_id')))) as $chat) {
            if (http_post('https://api.telegram.org/bot' . cfg('telegram_bot_token') . '/sendMessage',
                ['chat_id' => $chat, 'text' => $msg])) { $sent['telegram'] = 'telegram'; }
        }
        $sent = array_values($sent);
    }
    if (cfg('twilio_sid') && cfg('twilio_token') && cfg('twilio_from') && cfg('owner_phone')) {
        if (http_post('https://api.twilio.com/2010-04-01/Accounts/' . cfg('twilio_sid') . '/Messages.json',
            ['From' => cfg('twilio_from'), 'To' => cfg('owner_phone'), 'Body' => $msg],
            ['Authorization: Basic ' . base64_encode(cfg('twilio_sid') . ':' . cfg('twilio_token'))])) { $sent[] = 'twilio'; }
    }
    if (cfg('webhook_url')) {
        if (http_post(cfg('webhook_url'), json_encode(['text' => $msg, 'booking' => $b]), ['Content-Type: application/json'])) { $sent[] = 'webhook'; }
    }
    if (cfg('notify_email')) {
        $headers = 'From: bookings@' . preg_replace('/^www\./', '', $_SERVER['HTTP_HOST'] ?? 'localhost') . "\r\nContent-Type: text/plain; charset=utf-8";
        if (@mail(cfg('notify_email'), (($b['type'] ?? '') === 'learning' ? 'New learning enquiry: ' : 'New service enquiry: ') . $b['name'], $msg, $headers)) { $sent[] = 'email'; }
    }
    if (!$sent) { error_log("Queen's Salon: booking saved, no notification channel succeeded"); }
    return $sent;
}

// ---- Events -------------------------------------------------------------------------------
const EVENT_TYPES = ['Seminar', 'Class', 'Workshop', 'Photoshoot', 'Offer day', 'Other'];
const CHANNEL_URL = 'https://whatsapp.com/channel/0029VafxGKX6RGJH05H85110';

function site_origin(): string {
    return 'https://queenssalonacademy.com';
}

// Validates admin input for a new event. Returns [event, null] or [null, error message].
function clean_event(array $d): array {
    $e = [];
    foreach (['title' => 120, 'time' => 40, 'place' => 160, 'fee' => 80, 'description' => 900] as $k => $max) {
        $e[$k] = mb_substr(trim((string) ($d[$k] ?? '')), 0, $max);
    }
    $e['type'] = trim((string) ($d['type'] ?? ''));
    $e['date'] = trim((string) ($d['date'] ?? ''));
    $e['seats'] = max(0, min(500, (int) ($d['seats'] ?? 0)));
    if (mb_strlen($e['title']) < 3) { return [null, 'Please enter the event title.']; }
    if (!in_array($e['type'], EVENT_TYPES, true)) { return [null, 'Please choose an event type.']; }
    if (!preg_match('/^\d{4}-\d{2}-\d{2}$/', $e['date']) || !strtotime($e['date'])) { return [null, 'Please choose the event date.']; }
    if ($e['place'] === '') { return [null, 'Please enter the place.']; }
    $e['id'] = bin2hex(random_bytes(4));
    $e['created_at'] = date('Y-m-d\TH:i:s');
    return [$e, null];
}

function seats_taken(string $eventId): int {
    $n = 0;
    foreach (rows_read('registrations') as $r) { if (($r['event_id'] ?? '') === $eventId) { $n += (int) ($r['seats'] ?? 1); } }
    return $n;
}

// Ready-to-paste text for the WhatsApp Channel.
function event_message(array $e): string {
    $when = date('D, j M Y', strtotime($e['date'])) . (($e['time'] ?? '') !== '' ? ', ' . $e['time'] : '');
    $m = "*{$e['title']}*\n{$e['type']} at Queen's Salon & Academy, Kanpur\n\n";
    $m .= "Date: $when\nPlace: {$e['place']}\n";
    if (($e['fee'] ?? '') !== '') { $m .= "Fee: {$e['fee']}\n"; }
    if ((int) ($e['seats'] ?? 0) > 0) { $m .= "Seats: {$e['seats']} only\n"; }
    if (($e['description'] ?? '') !== '') { $m .= "\n{$e['description']}\n"; }
    $m .= "\nRegister here: " . site_origin() . "/events/#e-{$e['id']}";
    return $m;
}
