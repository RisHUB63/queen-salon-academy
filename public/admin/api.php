<?php
declare(strict_types=1);
require __DIR__ . '/session.php';
admin_session_start();

if (!admin_logged_in()) {
    json_out(401, ['ok' => false, 'error' => 'Not logged in']);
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
    $d = json_decode(file_get_contents('php://input', false, null, 0, 2000) ?: '', true);
    $action = is_array($d) ? ($d['action'] ?? '') : '';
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
