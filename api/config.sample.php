<?php
// Copy this file to config.php (same folder) and fill in what you use. Never share config.php.
// Leave a channel blank to skip it. Every filled-in channel fires on each booking.
return [
    // Password for the admin page at /admin/ (required, use a long random one)
    'admin_password' => '',

    // Email alert (works on Hostinger without extra setup)
    'notify_email' => '',

    // WhatsApp (or SMS) via Twilio
    'twilio_sid'   => '',
    'twilio_token' => '',
    'twilio_from'  => 'whatsapp:+14155238886',   // Twilio sandbox/sender number
    'owner_phone'  => 'whatsapp:+919648676976',  // owner's WhatsApp number

    // Telegram (free alternative)
    'telegram_bot_token' => '',
    'telegram_chat_id'   => '',  // who gets alerts; several ids allowed: '123456,-100987'

    // Zapier / Make / n8n webhook
    'webhook_url' => '',
];
