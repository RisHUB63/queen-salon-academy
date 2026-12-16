<?php
declare(strict_types=1);
require __DIR__ . '/session.php';
admin_session_start();

if (!admin_logged_in()) {
    json_out(401, ['ok' => false, 'error' => 'Not logged in']);
    exit;
}

if ($_SERVER['REQUEST_METHOD'] === 'GET' && isset($_GET['stats'])) {
    $hits = rows_read('hits');
    $today = date('Y-m-d');
    $from30 = date('Y-m-d', strtotime('-29 days'));
    $from7 = date('Y-m-d', strtotime('-6 days'));
    $days = [];
    for ($i = 29; $i >= 0; $i--) { $days[date('Y-m-d', strtotime("-$i days"))] = ['views' => 0, 'v' => []]; }
    $tot = ['today' => ['v' => [], 'views' => 0], 'd7' => ['v' => [], 'views' => 0], 'd30' => ['v' => [], 'views' => 0]];
    $pages = []; $src = []; $dev = []; $ev = []; $seenSrc = [];
    foreach ($hits as $h) {
        $d = $h['d'] ?? ''; if ($d < $from30) { continue; }
        if (($h['k'] ?? '') === 'e') { $ev[$h['e']] = ($ev[$h['e']] ?? 0) + 1; continue; }
        $v = $h['v'] ?? '';
        $days[$d]['views']++; $days[$d]['v'][$v] = 1;
        $tot['d30']['views']++; $tot['d30']['v'][$d . $v] = 1;
        if ($d >= $from7) { $tot['d7']['views']++; $tot['d7']['v'][$d . $v] = 1; }
        if ($d === $today) { $tot['today']['views']++; $tot['today']['v'][$v] = 1; }
        $pages[$h['p']] = ($pages[$h['p']] ?? 0) + 1;
        $s = $h['s'] ?? 'direct';
        if ($s !== 'internal' && !isset($seenSrc[$d . $v . $s])) { $seenSrc[$d . $v . $s] = 1; $src[$s] = ($src[$s] ?? 0) + 1; }
        $m = $h['m'] ?? 'desktop'; if (!isset($seenSrc['m' . $d . $v])) { $seenSrc['m' . $d . $v] = 1; $dev[$m] = ($dev[$m] ?? 0) + 1; }
    }
    arsort($pages); arsort($src);
    $top = fn(array $a) => array_map(fn($k, $n) => ['name' => (string) $k, 'n' => $n], array_slice(array_keys($a), 0, 8), array_slice(array_values($a), 0, 8));
    json_out(200, ['ok' => true,
        'totals' => array_map(fn($t) => ['visitors' => count($t['v']), 'views' => $t['views']], $tot),
        'days' => array_map(fn($d, $x) => ['d' => $d, 'visitors' => count($x['v']), 'views' => $x['views']], array_keys($days), array_values($days)),
        'pages' => $top($pages), 'sources' => $top($src), 'devices' => $dev, 'events' => $ev,
        'since' => $hits ? ($hits[0]['d'] ?? null) : null]);
    exit;
}

if ($_SERVER['REQUEST_METHOD'] === 'GET' && isset($_GET['events'])) {
    $regs = rows_read('registrations');
    $events = array_map(function ($e) use ($regs) {
        $e['registered'] = array_sum(array_map(fn($r) => ($r['event_id'] ?? '') === $e['id'] ? (int) ($r['seats'] ?? 1) : 0, $regs));
        $e['msg'] = event_message($e);
        return $e;
    }, rows_read('events'));
    usort($events, fn($a, $b) => strcmp($b['date'], $a['date']));
    json_out(200, ['ok' => true, 'events' => $events, 'regs' => array_reverse($regs), 'today' => date('Y-m-d')]);
    exit;
}

if ($_SERVER['REQUEST_METHOD'] === 'GET') {
    json_out(200, ['ok' => true, 'bookings' => array_reverse(rows_read('bookings'))]);
    exit;
}

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    if (!hash_equals((string) ($_SESSION['csrf'] ?? ''), (string) ($_SERVER['HTTP_X_CSRF'] ?? ''))) {
        json_out(403, ['ok' => false, 'error' => 'Bad token']);
        exit;
    }
    $d = json_decode(file_get_contents('php://input', false, null, 0, 8000) ?: '', true);
    $action = is_array($d) ? ($d['action'] ?? '') : '';
    if ($action === 'event_save') {
        [$e, $err] = clean_event($d);
        if ($err) { json_out(400, ['ok' => false, 'error' => $err]); exit; }
        rows_append('events', $e);
        $msg = event_message($e);
        json_out(200, ['ok' => true, 'id' => $e['id'], 'msg' => $msg]);
        if (function_exists('fastcgi_finish_request')) { fastcgi_finish_request(); }
        notify_owner(['name' => $e['title'], 'raw' => "New event published on the website.\nPaste this into the WhatsApp Channel:\n\n" . $msg]);
        exit;
    }
    if ($action === 'event_delete') {
        $id = (string) ($d['id'] ?? '');
        $ev = rows_read('events'); $keep = array_values(array_filter($ev, fn($r) => ($r['id'] ?? '') !== $id));
        if (count($keep) === count($ev)) { json_out(404, ['ok' => false]); exit; }
        rows_replace('events', $keep);
        rows_replace('registrations', array_values(array_filter(rows_read('registrations'), fn($r) => ($r['event_id'] ?? '') !== $id)));
        json_out(200, ['ok' => true]);
        exit;
    }
    if ($action === 'reg_delete') {
        $id = (string) ($d['id'] ?? '');
        $rg = rows_read('registrations'); $keep = array_values(array_filter($rg, fn($r) => ($r['id'] ?? '') !== $id));
        if (count($keep) === count($rg)) { json_out(404, ['ok' => false]); exit; }
        rows_replace('registrations', $keep);
        json_out(200, ['ok' => true]);
        exit;
    }
    if ($action === 'delete' || $action === 'delete_cancelled') {
        $rows = rows_read('bookings');
        $keep = array_values(array_filter($rows, fn($r) => $action === 'delete'
            ? ($r['id'] ?? '') !== ($d['id'] ?? null)
            : ($r['status'] ?? 'new') !== 'cancelled'));
        $removed = count($rows) - count($keep);
        if ($removed > 0) { rows_replace('bookings', $keep); }
        json_out($removed > 0 || $action === 'delete_cancelled' ? 200 : 404, ['ok' => $removed > 0 || $action === 'delete_cancelled', 'removed' => $removed]);
        exit;
    }
    $status = $d['status'] ?? '';
    if (!is_array($d) || !in_array($status, ['new', 'contacted', 'confirmed', 'cancelled'], true)) {
        json_out(400, ['ok' => false, 'error' => 'Bad status']);
        exit;
    }
    $rows = rows_read('bookings');
    $hit = false;
    foreach ($rows as &$r) {
        if (($r['id'] ?? '') === ($d['id'] ?? null)) { $r['status'] = $status; $hit = true; }
    }
    unset($r);
    if ($hit) { rows_replace('bookings', $rows); }
    json_out($hit ? 200 : 404, ['ok' => $hit]);
    exit;
}

json_out(405, ['ok' => false]);
