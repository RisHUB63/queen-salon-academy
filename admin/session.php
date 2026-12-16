<?php
declare(strict_types=1);
require __DIR__ . '/../api/lib.php';

function admin_session_start(): void {
    $https = (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off') || (($_SERVER['HTTP_X_FORWARDED_PROTO'] ?? '') === 'https');
    session_set_cookie_params(['lifetime' => 0, 'path' => '/', 'secure' => $https, 'httponly' => true, 'samesite' => 'Strict']);
    session_name('qsa_admin');
    session_start();
}

function admin_logged_in(): bool {
    return !empty($_SESSION['admin']) && $_SESSION['admin'] === true;
}
