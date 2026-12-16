<?php
// Privacy-friendly first-party visit counter: no cookies, no IP stored, no third party.
// A visitor is a daily hash of IP + browser, so people cannot be followed across days.
declare(strict_types=1);
require __DIR__ . '/lib.php';

http_response_code(204);
if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') { exit; }
if (!empty($_COOKIE['qsa_admin'])) {                                            // do not count the owner while logged in
    session_name('qsa_admin');
    @session_start(['read_and_close' => true]);
    if (!empty($_SESSION['admin'])) { exit; }
}
$ua = (string) ($_SERVER['HTTP_USER_AGENT'] ?? '');
if ($ua === '' || preg_match('/bot|crawl|spider|slurp|facebookexternalhit|preview|headless|python|curl|wget|monitor|lighthouse|pingdom|uptime/i', $ua)) { exit; }

$d = json_decode((string) file_get_contents('php://input', false, null, 0, 2000), true);
if (!is_array($d)) { exit; }

$path = (string) ($d['p'] ?? '');
if (!preg_match('#^/[A-Za-z0-9_\-./]{0,100}$#', $path)) { exit; }
$kind = ($d['k'] ?? '') === 'e' ? 'e' : 'v';
$event = '';
if ($kind === 'e') {
    $event = (string) ($d['e'] ?? '');
    if (!in_array($event, ['call', 'whatsapp', 'instagram', 'directions', 'enquiry'], true)) { exit; }
}

// where the visit came from: a utm_source tag wins, then the referring site, else direct
$own = preg_replace('/^www\.|:\d+$/', '', strtolower((string) ($_SERVER['HTTP_HOST'] ?? '')));
$own = preg_replace('/:\d+$/', '', $own);
$src = 'direct';
$utm = strtolower(preg_replace('/[^A-Za-z0-9_\-.]/', '', (string) ($d['u'] ?? '')));
$ref = (string) parse_url((string) ($d['r'] ?? ''), PHP_URL_HOST);
$ref = preg_replace('/^(www|m|l|lm)\./', '', strtolower($ref));
if ($utm !== '') { $src = mb_substr($utm, 0, 40); }
elseif ($ref !== '' && $ref === $own) { $src = 'internal'; }
elseif ($ref !== '') { $src = mb_substr($ref, 0, 60); }

$f = data_file('hits');
if (is_file($f) && filesize($f) > 8 * 1024 * 1024) { exit; }                    // safety cap

$day = date('Y-m-d');
$visitor = substr(hash('sha256', ($_SERVER['REMOTE_ADDR'] ?? '') . '|' . $ua . '|' . $day . '|' . __DIR__), 0, 12);
rows_append('hits', [
    'd' => $day, 'h' => (int) date('G'), 'k' => $kind, 'p' => $path, 'e' => $event, 's' => $src, 'v' => $visitor,
    'm' => ((int) ($d['w'] ?? 1024)) < 768 ? 'mobile' : 'desktop',
]);
