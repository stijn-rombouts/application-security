# Security Audit Findings & Analysis Report

**Target Application**: Interest Test web application (Laravel 12)

**Audit Date**: April 2026, **verification retest**: 7 December 2026

**Scope**: SCA (Dependencies), SAST (Source Code), IaC (Docker Infrastructure), DAST (Dynamic Testing)

---

## 📋 Management Summary

*For management and other non-technical readers. The rest of the report is meant for developers.*

### Overall security level: ⚠️ Needs improvement. Fix the high items before relying on it for real client data

The application handles personal data and test results of clients. The basics are partly in place (error details are hidden from visitors, and repeated guessing on one account is blocked), but we could demonstrate ways around the protection of accounts and screens.

### Which vulnerabilities are there, and how critical are they?

| Level | What is wrong | What could happen | Proven? | Action |
| :--- | :--- | :--- | :--- | :--- |
| 🟠 **High** | The login does not stop someone who tries one common password on many accounts. | Accounts with weak passwords can be taken over unnoticed. | Yes, we logged in this way. | Within 2 weeks |
| 🟠 **High** | Database and cache passwords are short and stored with the source code. | Anyone with access to the code has these passwords. | Yes | Within 2 weeks |
| 🟡 **Medium** | Internal parts of the system (database, cache, application engine) are opened more widely than needed by the server configuration. They are **not reachable from the internet**: a reverse proxy only lets website traffic through. | Someone who is already inside the internal network could attack the data or the server directly. | Yes in a test copy. The internet shielding is as described by the application owner. | Within 1 month |
| 🟡 **Medium** | A staff member can enter a "name" that is actually a hidden program. | It runs in a colleague's browser and can act on their behalf. | Yes | Within 1 month |
| 🟡 **Medium** | Errors in the website are not being recorded. | Attacks and faults can go unnoticed. | Yes | Within 1 month |
| 🟡 **Medium** | Parts of the system run with full administrator rights. | If someone breaks in, the damage is larger. | Yes | Within 1 month |
| ⚪ **Low** | Four smaller points: an admin tool weakness, a broken second login address, unnecessary software and no automatic health check. | Limited. | Yes | Planned maintenance |
| ⚪ **Low** | Three warnings from the automatic scanners (one labelled "critical" by the scanner). | We found no way to abuse them in this application. | Tested or code-checked | Update during maintenance |

**In numbers**: 0 critical, 2 high, 4 medium. The remaining points are low.

### What we ask management to decide

1. **Within 2 weeks**: fix the login protection and replace the stored passwords. Estimated effort: 1 to 2 developer days.
2. **Within 1 month**: fix the medium points. Estimated effort: 2 to 3 developer days.
3. **Ongoing**: schedule monthly software updates. Since the audit in April, many new warnings about outdated components have been published and these have not yet been assessed.

---

## 🛠️ Security Audit Methodology & Tooling

The audit used a multi-layered approach combining automated scanning and manual verification. Below are the tools employed and how they were applied.

### Software Composition Analysis (SCA)
*   **`composer audit`**: 
    *   **Purpose**: Checks the application's PHP dependencies against the GitHub Advisory Database.
    *   **Usage**: Executed `composer audit` to identify vulnerabilities in the `composer.lock` file.
*   **`npm audit`**: 
    *   **Purpose**: Scans the JavaScript dependency tree for known security vulnerabilities.
    *   **Usage**: Executed `npm audit` to analyze `package.json` and `package-lock.json`.
*   **`Snyk`**: 
    *   **Purpose**: A comprehensive security platform that identifies vulnerability paths and provides remediation advice.
    *   **Usage**: Used `snyk test` to cross-verify findings from internal audit tools and identify specific exploit paths.

### Static Application Security Testing (SAST)
*   **`Larastan`**: 
    *   **Purpose**: A static analysis wrapper for PHPStan specifically designed for Laravel.
    *   **Usage**: Scanned the source code to find potential logic errors and security anti-patterns.
*   **`Gitleaks`**: 
    *   **Purpose**: Specifically designed to find secrets, API keys, and tokens in git history.
    *   **Usage**: Ran a full repository scan to ensure no credentials were accidentally committed.

### Infrastructure & Container Security
*   **`Trivy`**: 
    *   **Purpose**: A versatile security scanner for container images and configuration files (IaC).
    *   **Usage**: Scanned `Dockerfile` and `Dockerfile.nginx` for misconfigurations like root user execution and insecure base images.

### Dynamic Application Security Testing (DAST)
*   **`OWASP ZAP Fuzzer`**: 
    *   **Purpose**: A web fuzzer used to send payloads to application endpoints to test for vulnerabilities like brute-force and injection.
    *   **Usage**: Configured to rotate usernames and passwords against the login endpoint to test rate limiting effectiveness.

---

## 🚦 Vulnerability Triage

### How a finding was classified

A scanner reporting something is not proof. Each finding was therefore tested against a running copy of the application (production Docker setup: nginx, PHP-FPM, MariaDB, Redis, seeded with test accounts, reachable from localhost only).

*   **True Positive**: the weakness was reproduced in this application or its containers.
*   **False Positive (in this application)**: the scanner is right that the component version is vulnerable, but the vulnerable function cannot be reached here. It should still be updated.

**Severity** below is the risk for *this* application, which can differ from the generic scanner score.

| Finding ID | Vulnerability | Source | Scanner severity | Severity here | Verdict |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **AUTH-01** | No IP-based login rate limiting | ZAP Fuzzer | n/a | **High** | True Positive |
| **SEC-01** | Passwords committed in `.env.test.prod` | Manual (retest) | not flagged | **High** | True Positive |
| **NET-01** | PHP-FPM, MariaDB and Redis ports published (internal network only) | Manual (retest) | n/a | **Medium** | True Positive |
| **XSS-01** | Stored XSS in "assign test" window | Manual (retest) | not flagged | **Medium** | True Positive |
| **LOG-01** | Web errors are not logged | Manual (retest) | n/a | **Medium** | True Positive |
| **IAC-01** | Containers start as root | Trivy | High | **Medium** | True Positive |
| **SCA-04** | `psy/psysh` local privilege escalation | composer audit | Medium | **Low** | True Positive |
| **AUTH-02** | Second login route `POST /login` crashes | Manual (retest) | n/a | **Low** | True Positive |
| **IAC-02** | Missing `--no-install-recommends` | Trivy | Medium | **Low** | True Positive |
| **IAC-03** | Missing `HEALTHCHECK` | Trivy | Low | **Low** | True Positive |
| **SCA-01** | [`lodash` code injection (CVE-2026-4800)](https://nvd.nist.gov/vuln/detail/CVE-2026-4800) | npm audit | Critical | **Low** | False Positive here |
| **SCA-02** | [`symfony/http-foundation` auth bypass (CVE-2025-64500)](https://nvd.nist.gov/vuln/detail/CVE-2025-64500) | composer audit | High | **Low** | False Positive here |
| **SCA-03** | `league/commonmark` XSS / SSRF | composer audit | Medium | **Low** | False Positive here |

SCA-01, SCA-02 and IAC-01 were rated higher in the April version. Testing in the running application showed the real risk is lower.

NET-01 would be Critical on a directly exposed host. It is rated **Medium** because the whole application runs behind a reverse proxy that only exposes ports 80 and 443.

---

## 🧪 Verification Evidence

Test scripts and the screenshot are in [`evidence/`](evidence/).

### NET-01: Internal services published (True Positive)
*   **Test**: [`net-01-fastcgi.py`](evidence/net-01-fastcgi.py) speaks FastCGI straight to port 9000, without nginx.
*   **Result**: PHP-FPM executed the application and answered (`X-Powered-By: PHP/8.4.13`).
*   **Why it is real**: [`compose.test.prod.yml`](code/compose.test.prod.yml) publishes `9000`, `3306` and `6379` without a bind address, so Docker listens on all interfaces. An exposed FastCGI port is a well-known route to remote code execution.
*   **Why Medium**: in the deployed environment the application is behind a reverse proxy and only ports 80 and 443 are open to the internet, so 9000, 3306 and 6379 cannot be reached from outside. The remaining risk is an attacker who already has access to the internal network or the host.
*   **Limit**: only a harmless request was sent, to a local copy. The reverse proxy setup is as described by the application owner and was not tested in this audit.

### AUTH-01: Password spraying (True Positive)
*   **Test**: [`auth-01-spraying.py`](evidence/auth-01-spraying.py) sends real Livewire login requests with a valid CSRF token, as a browser would.

| Scenario | Result |
| :--- | :--- |
| Same username, 8 wrong passwords | Attempts 1-5 rejected, **6-8 throttled** |
| 30 different usernames, one password, one IP | **30 of 30 processed, never throttled** |
| Spray that includes an existing test account | **Logged in** |

*   **Why it is real**: the throttle key is `username|ip`, so every new username starts at zero. The login in the last row used the seeded test password, which shows the mechanism and says nothing about real users' passwords.

### SEC-01: Committed passwords (True Positive)
*   **Test**: `git ls-files` lists `code/.env.test.prod`, and it contains values for `DB_PASSWORD` (8 characters) and `REDIS_PASSWORD` (5 characters).
*   **Why it is real**: everyone with repository access can read them, and the services using them are reachable from the internal network (NET-01). Gitleaks did not flag these values, so its clean result in April was a **false negative**.

### XSS-01: Stored cross-site scripting (True Positive)
*   **Test**: logged in as a mentor, created a client with the first name `<img src=x onerror="this.replaceWith('[XSS: ...]')">`, then chose **Test toewijzen** (assign test).
*   **Result**: the injected JavaScript ran in the browser. The client list shows the same name as harmless text, the window does not.

![Injected JavaScript running in the assign test window](evidence/xss-001-assign-test.png)

*   **Why it is real**: [`assign-tests-to-client-modal.blade.php`](code/resources/views/roles/staff/assign-tests-to-client-modal.blade.php#L5) prints the name with `{!! !!}` (no escaping). Admins use the same component; the admin screen itself was not tested.

### LOG-01: Errors are not logged (True Positive)
*   **Test**: triggered a server error (AUTH-02) and read `storage/logs/laravel.log`.
*   **Result**: nothing was written. The file belonged to `root` with mode `644`, while PHP workers run as `www-data`. After changing the permissions, the same error appeared.
*   **Why it happens**: the entrypoint fixes ownership *before* it waits for the database. Errors during that wait create the log file as `root`.

### IAC-01: Root containers (True Positive, lower severity)
*   **Test**: `docker exec app id` and `docker top`.
*   **Result**: both containers default to `uid=0`, and the PHP-FPM and nginx **master** processes run as root. The **workers** that handle web requests run as `www-data` and `nginx`.
*   **Why Medium instead of High**: a bug in the web application does not directly give root. It needs a second step.

### SCA-04: PsySH auto-load (True Positive, low risk)
*   **Test**: placed a `.psysh.php` file in a writable directory and started `php artisan tinker` there as root.
*   **Result**: the planted file ran as `uid=0`.
*   **Why Low**: an attacker must already be able to write a file, and an administrator must start tinker in that folder. `www-data` cannot write to the application root, only below `storage/`.

### AUTH-02: Broken second login route (True Positive)
*   **Test**: `POST /login` with a valid CSRF token.
*   **Result**: HTTP 500, `Rate limiter [login] is not defined`.
*   **Why Low**: it cannot be used to log in at the moment. Adding only the missing limiter would open a second login path that also needs the AUTH-01 protection.

### IAC-02 and IAC-03 (True Positive, hardening)
*   **IAC-02**: simulating the Dockerfile's `apt-get install` gives **603 packages, or 404 with `--no-install-recommends`**.
*   **IAC-03**: `docker inspect` shows no health check on `app` and `nginx` (`db` has one).

### SCA-01: lodash (False Positive in this application)
*   **Test 1**: [`sca-01-lodash.js`](evidence/sca-01-lodash.js), run inside the app container, **did** execute injected code with the installed `4.17.23`. The library is vulnerable.
*   **Test 2**: lodash is only pulled in by `concurrently`, a developer tool. `concurrently` never calls `_.template`, and the built browser files contain no lodash.
*   **Why False Positive**: no request to the application reaches the vulnerable function.

### SCA-02: Symfony PATH_INFO (False Positive in this application)
*   **Test 1**: [`sca-02-pathinfo.php`](evidence/sca-02-pathinfo.php) returns `pathInfo = 'admin/dashboard'` (no leading `/`). The library bug is present.
*   **Test 2**: unauthenticated requests to `/index.phpadmin/dashboard` and `/index.phpsuperadmin/dashboard` return **404**; `/admin/dashboard` redirects to the login page.
*   **Why False Positive**: access control is attached to routes (`role:` middleware), and the code has no path-prefix checks that the bug could bypass.

### SCA-03: CommonMark (False Positive in this application)
*   **Test**: code review only. The application never renders user-supplied Markdown. The only Markdown mail is Laravel's standard notification template, and the join request mail is a normal Blade view.
*   **Why False Positive**: there is no input path to the parser.

---

## 🛠️ Technical Remediation Guide

These fixes are recommendations. They have not been applied or retested.

### HIGH

#### [AUTH-01] Insufficient Rate Limiting (Missing IP-based Throttling)
*   **Affected File**: [`code/app/Livewire/Auth/Login.php`](code/app/Livewire/Auth/Login.php#L72-L96)
*   **Risk**: Vulnerable to "Password Spraying" from a single IP (WSTG-ATHN-03).
*   **Current Vulnerable Code**:
    In [`code/app/Livewire/Auth/Login.php`](code/app/Livewire/Auth/Login.php#L74-L96):
    ```php
    /**
     * Ensure the authentication request is not rate limited.
     */
    protected function ensureIsNotRateLimited(): ?string
    {
        if (! RateLimiter::tooManyAttempts($this->throttleKey(), 5)) {
            return null;
        }

        event(new Lockout(request()));

        $seconds = RateLimiter::availableIn($this->throttleKey());

        return __('auth.throttle', [
            'seconds' => $seconds,
            'minutes' => ceil($seconds / 60),
        ]);
    }

    /**
     * Get the authentication rate limiting throttle key.
     */
    protected function throttleKey(): string
    {
        return Str::transliterate(Str::lower($this->username).'|'.request()->ip());
    }
    ```
*   **Why Password Spraying Works**:
    The throttle key `Str::lower($this->username).'|'.request()->ip()` pairs the username with the IP. When an attacker carries out a password spraying attack, they test a single password across hundreds of different usernames from the same IP. Because `$this->username` changes on every attempt, a brand new throttle key is generated each time, and the threshold of 5 attempts is never reached.
*   **What Should Be There**:
    Implement a dual-tier rate limiting strategy that enforces a global IP throttle in addition to the per-account throttle:
    ```php
    protected function ipThrottleKey(): string
    {
        return 'login-ip|'.request()->ip();
    }

    protected function ensureIsNotRateLimited(): ?string
    {
        // 1. Protect specific account (username + IP)
        if (RateLimiter::tooManyAttempts($this->throttleKey(), 5)) {
            $seconds = RateLimiter::availableIn($this->throttleKey());
            return __('auth.throttle', ['seconds' => $seconds, 'minutes' => ceil($seconds / 60)]);
        }

        // 2. Protect login endpoint from IP spraying (e.g., max 20 attempts per minute across any username)
        if (RateLimiter::tooManyAttempts($this->ipThrottleKey(), 20)) {
            $seconds = RateLimiter::availableIn($this->ipThrottleKey());
            return __('auth.throttle', ['seconds' => $seconds, 'minutes' => ceil($seconds / 60)]);
        }

        return null;
    }
    ```
    And in `validateCredentials()`, increment both rate limiters on failure:
    ```php
    RateLimiter::hit($this->throttleKey());
    RateLimiter::hit($this->ipThrottleKey());
    ```
*   **Documentation**: [Laravel rate limiting](https://laravel.com/docs/12.x/rate-limiting), [WSTG-ATHN-03](https://owasp.org/www-project-web-security-testing-guide/v42/4-Web_Application_Security_Testing/04-Authentication_Testing/03-Testing_for_Weak_Lock_Out_Mechanism)

#### [SEC-01] Remove committed passwords
*   Generate new, long random passwords for MariaDB and Redis. The old ones stay in git history, so changing them is the essential step.
*   Run `git rm --cached code/.env.test.prod`, add it to `.gitignore` and commit only an example file without values.
*   Add a `.dockerignore` that excludes `.env*`; the Dockerfile uses `COPY . .`.

### MEDIUM

#### [NET-01] Stop publishing internal services
*   Remove the `ports:` entries of `app`, `db` and `redis` in [`compose.test.prod.yml`](code/compose.test.prod.yml). Containers reach each other over the Compose network without them. If host access is needed, bind to `127.0.0.1:3306:3306`.
*   **Documentation**: [Docker port publishing](https://docs.docker.com/engine/network/port-publishing/)

#### [XSS-01] Escape the client name
*   In [`assign-tests-to-client-modal.blade.php`](code/resources/views/roles/staff/assign-tests-to-client-modal.blade.php#L5), keep the `<strong>` from the translation but escape the user input with `e()`:
    ```blade
    {!! __('manage-clients.selectTestsForClient', ['client' => e($client->first_name . ' ' . $client->last_name)]) !!}
    ```
*   **Documentation**: [Laravel Blade, displaying unescaped data](https://laravel.com/docs/12.x/blade#displaying-unescaped-data)

#### [LOG-01] Fix log ownership
*   In [`php-fpm-entrypoint`](code/php-fpm-entrypoint), run the `chown -R www-data:www-data storage` step again after the migrations, or log to `stderr` (`LOG_CHANNEL=stderr`).
*   **Documentation**: [Laravel logging](https://laravel.com/docs/12.x/logging)

#### [IAC-01] Containerized Processes Running as Root
*   **Affected Files**: [`code/Dockerfile`](code/Dockerfile#L39-L48) and [`code/Dockerfile.nginx`](code/Dockerfile.nginx#L10-L15)
*   **Risk**: A compromised container process gains root access to the container filesystem and potentially the host machine.
*   **Current Vulnerable Configuration**:
    In [`code/Dockerfile`](code/Dockerfile#L39-L48):
    ```dockerfile
    # Copy entrypoint
    COPY ./php-fpm-entrypoint /usr/local/bin/php-entrypoint

    # Give permissions to everything in bin/
    RUN chmod a+x /usr/local/bin/*

    ENTRYPOINT ["/usr/local/bin/php-entrypoint"]

    CMD ["php-fpm"]
    ```
    Neither `Dockerfile` nor `Dockerfile.nginx` specifies a `USER` directive, causing container processes (`php-fpm` and `nginx`) to run with root privileges (`UID 0`).
*   **What Should Be There**:
    A non-root user should be created and activated with the `USER` instruction before runtime, ensuring the container adheres to the principle of least privilege:
    ```dockerfile
    # Create dedicated user and assign appropriate ownership
    RUN useradd -G www-data -u 1000 -d /home/appuser appuser \
        && chown -R appuser:appuser /usr/share/nginx/html

    # Switch to non-root user
    USER appuser

    ENTRYPOINT ["/usr/local/bin/php-entrypoint"]
    CMD ["php-fpm"]
    ```
    For [`code/Dockerfile.nginx`](code/Dockerfile.nginx), either use an unprivileged base image (`nginxinc/nginx-unprivileged:alpine`) or switch to `USER nginx` after granting access to the necessary cache/pid directories and running on an unprivileged port (e.g. 8080).

    The current entrypoint runs `npm ci`, `chown` and migrations at startup. Move these to the image build (or a separate init step) first, otherwise they fail as a non-root user.
*   **Documentation**: [Dockerfile `USER`](https://docs.docker.com/reference/dockerfile/#user)

### LOW

#### [AUTH-02] Decide on one login route
*   Disable Fortify's unused login route, or define `RateLimiter::for('login', ...)` with the same per-account and per-IP limits as AUTH-01.
*   **Documentation**: [Laravel Fortify](https://laravel.com/docs/12.x/fortify)

#### [SCA-04], [IAC-02], [IAC-03]
*   `composer update psy/psysh` (`>= 0.12.19`).
*   Add `--no-install-recommends` to `apt-get install` and retest the image build.
*   Add a `HEALTHCHECK` to both images.

#### [SCA-01] lodash: Arbitrary Code Injection
*   **CVE / Advisory**: [CVE-2026-4800](https://nvd.nist.gov/vuln/detail/CVE-2026-4800) | [GHSA-35jh-r3h4-6jhm](https://github.com/advisories/GHSA-35jh-r3h4-6jhm)
*   **Generic severity**: **9.8 Critical** (CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H)
*   **Risk**: Attackers can execute arbitrary JavaScript in the application context by passing crafted key names into `_.template` options imports or exploiting prototype pollution chains.
*   **Remediation**: Update `lodash` to version `4.18.1` or later using `npm audit fix` or by updating `package.json`.

#### [SCA-02] symfony/http-foundation: Authorization Bypass
*   **CVE / Advisory**: [CVE-2025-64500](https://nvd.nist.gov/vuln/detail/CVE-2025-64500) | [FriendsOfPHP Advisory](https://github.com/FriendsOfPHP/security-advisories/blob/master/symfony/http-foundation/CVE-2025-64500.yaml)
*   **Generic severity**: **7.3 High** (CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:L/I:L/A:L)
*   **Risk**: The `Request` class incorrectly parses the `PATH_INFO` server variable, producing a path without a leading `/`. Firewalls and prefix-based access control rules (such as `/admin`) can be bypassed.
*   **Remediation**: Update Symfony core dependencies to version `>= 7.3.7` (or `6.4.29` / `5.4.50`) using `composer update symfony/http-foundation`.

#### [SCA-03] league/commonmark
*   `composer update league/commonmark --with-dependencies`.

---

## ⚠️ Not Yet Assessed

*   **New advisories since April**: on 7 December 2026 `composer audit` reports 85 advisories in 16 packages and `npm audit` reports 12 vulnerable packages (2 critical, 8 high). Apart from the findings above, these have not been triaged.
*   **Authorization in the "assign test" component**: `openForClient()` loads any user ID without an ownership check in the code. This should be tested for access across organisations.
*   **Live environment**: all tests ran on a local copy.

---

## ✅ Verified Secure Configurations
*   **Information Leakage**: `APP_DEBUG` is `false` in `.env.test.prod`.
*   **Per-account throttling**: confirmed to block after 5 failed attempts.
*   **Output escaping**: the client list showed the XSS payload as plain text.
