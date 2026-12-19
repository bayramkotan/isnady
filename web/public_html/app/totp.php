<?php
// isnady.net 0.0.34 — two-step sign-in: time-based one-time codes (RFC 6238; SHA-1, 30 s, 6 digits), the codes of
// Google Authenticator, Microsoft Authenticator, Aegis, 1Password… The secret is 20 random bytes in base32; a code is
// taken within one step either side (clocks drift) and never twice (the last step used is kept).
declare(strict_types=1);

const TOTP_STEP = 30;
const TOTP_DIGITS = 6;
const B32 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ234567';

function totp_secret(): string
{
    $bytes = random_bytes(20);
    $bits = '';
    foreach (str_split($bytes) as $c) {
        $bits .= str_pad(decbin(ord($c)), 8, '0', STR_PAD_LEFT);
    }
    $out = '';
    foreach (str_split($bits, 5) as $chunk) {
        $out .= B32[bindec(str_pad($chunk, 5, '0'))];
    }
    return $out;
}

function totp_raw(string $secret): string
{
    $secret = strtoupper(preg_replace('/[^A-Za-z2-7]/', '', $secret));
    $bits = '';
    foreach (str_split($secret) as $c) {
        $bits .= str_pad(decbin(strpos(B32, $c)), 5, '0', STR_PAD_LEFT);
    }
    $out = '';
    foreach (str_split($bits, 8) as $byte) {
        if (strlen($byte) === 8) {
            $out .= chr(bindec($byte));
        }
    }
    return $out;
}

function totp_code(string $secret, int $counter): string
{
    $hash = hash_hmac('sha1', pack('N2', 0, $counter), totp_raw($secret), true);
    $o = ord($hash[19]) & 0x0f;
    $n = ((ord($hash[$o]) & 0x7f) << 24) | (ord($hash[$o + 1]) << 16) | (ord($hash[$o + 2]) << 8) | ord($hash[$o + 3]);
    return str_pad((string) ($n % (10 ** TOTP_DIGITS)), TOTP_DIGITS, '0', STR_PAD_LEFT);
}

/** The step the code belongs to, or null: within one step either side, and later than $last (no code twice). */
function totp_check(string $secret, string $code, int $last = 0): ?int
{
    $code = preg_replace('/\D/', '', $code);
    if (strlen($code) !== TOTP_DIGITS) {
        return null;
    }
    $now = intdiv(time(), TOTP_STEP);
    foreach ([0, -1, 1] as $d) {
        $c = $now + $d;
        if ($c > $last && hash_equals(totp_code($secret, $c), $code)) {
            return $c;
        }
    }
    return null;
}

function totp_uri(string $secret, string $account): string
{
    return 'otpauth://totp/' . rawurlencode('isnady.net:' . $account) . '?secret=' . $secret
         . '&issuer=' . rawurlencode('isnady.net') . '&algorithm=SHA1&digits=' . TOTP_DIGITS . '&period=' . TOTP_STEP;
}

/** Ten recovery codes, each usable once: shown once, kept only as hashes. */
function totp_recovery(): array
{
    $codes = [];
    for ($i = 0; $i < 10; $i++) {
        $raw = strtolower(bin2hex(random_bytes(5)));
        $codes[] = substr($raw, 0, 5) . '-' . substr($raw, 5);
    }
    return $codes;
}
