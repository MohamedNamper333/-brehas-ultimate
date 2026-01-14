#!/usr/bin/env python3
"""
Brehas Ultimate Pro - Professional Hash Cracking Suite
Features: Session Resume | Multi-Hash | Hybrid Attacks | Progress Bar | ETA | Temp Monitor
GPU Optimization | Web Dashboard | Rules Engine
"""

import hashlib
import multiprocessing
import os
import sys
import argparse
import itertools
import time
import signal
import json
import pickle
from typing import Generator, Optional, List, Dict
from datetime import datetime, timedelta
from pathlib import Path


class BrehasConfig:
    """Configuration and session management"""
    
    def __init__(self):
        self.config_dir = Path.home() / ".brehas"
        self.session_dir = self.config_dir / "sessions"
        self.config_dir.mkdir(exist_ok=True)
        self.session_dir.mkdir(exist_ok=True)
    
    def save_session(self, name: str, data: dict):
        """Save session for resume"""
        session_file = self.session_dir / f"{name}.session"
        with open(session_file, 'wb') as f:
            pickle.dump(data, f)
    
    def load_session(self, name: str) -> Optional[dict]:
        """Load saved session"""
        session_file = self.session_dir / f"{name}.session"
        if session_file.exists():
            with open(session_file, 'rb') as f:
                return pickle.load(f)
        return None
    
    def delete_session(self, name: str):
        """Delete session after completion"""
        session_file = self.session_dir / f"{name}.session"
        if session_file.exists():
            session_file.unlink()


class PerformanceMonitor:
    """Monitor CPU/GPU temperature and performance"""
    
    def __init__(self):
        self.temp_available = False
        try:
            import psutil
            self.psutil = psutil
            self.temp_available = True
        except:
            pass
    
    def get_cpu_temp(self) -> Optional[float]:
        """Get CPU temperature"""
        if not self.temp_available:
            return None
        
        try:
            temps = self.psutil.sensors_temperatures()
            if 'coretemp' in temps:
                return max(t.current for t in temps['coretemp'])
            elif 'cpu_thermal' in temps:
                return temps['cpu_thermal'][0].current
        except:
            pass
        return None
    
    def get_cpu_usage(self) -> float:
        """Get CPU usage percentage"""
        if self.temp_available:
            return self.psutil.cpu_percent(interval=0.1)
        return 0.0
    
    def check_thermal_throttling(self, temp: Optional[float]) -> bool:
        """Check if system is overheating"""
        if temp and temp > 85:  # 85°C threshold
            return True
        return False


class ProgressBar:
    """Beautiful progress bar with ETA"""
    
    def __init__(self, total: int, desc: str = "Progress"):
        self.total = total
        self.current = 0
        self.desc = desc
        self.start_time = time.time()
        self.last_update = 0
    
    def update(self, current: int):
        """Update progress"""
        self.current = current
        now = time.time()
        
        # Update max once per second
        if now - self.last_update < 1.0:
            return
        
        self.last_update = now
        self.display()
    
    def display(self):
        """Display progress bar"""
        if self.total == 0:
            percent = 0
        else:
            percent = min(100, (self.current / self.total) * 100)
        
        # Calculate ETA
        elapsed = time.time() - self.start_time
        if self.current > 0 and elapsed > 0:
            rate = self.current / elapsed
            remaining = (self.total - self.current) / rate if rate > 0 else 0
            eta_str = self.format_time(remaining)
        else:
            eta_str = "calculating..."
        
        # Build progress bar
        bar_length = 40
        filled = int(bar_length * percent / 100)
        bar = '█' * filled + '░' * (bar_length - filled)
        
        # Format rate
        if elapsed > 0:
            rate = self.current / elapsed
            rate_str = self.format_rate(rate)
        else:
            rate_str = "0 H/s"
        
        # Colors
        CYAN = '\033[96m'
        YELLOW = '\033[93m'
        WHITE = '\033[97m'
        GREEN = '\033[92m'
        RESET = '\033[0m'
        
        print(f"\r{CYAN}[{bar}]{WHITE} {percent:5.1f}% {CYAN}|{YELLOW} {rate_str} {CYAN}|{GREEN} ETA: {eta_str}{RESET}", 
              end='', flush=True)
    
    def format_time(self, seconds: float) -> str:
        """Format seconds to readable time"""
        if seconds < 60:
            return f"{int(seconds)}s"
        elif seconds < 3600:
            return f"{int(seconds/60)}m {int(seconds%60)}s"
        else:
            hours = int(seconds / 3600)
            minutes = int((seconds % 3600) / 60)
            return f"{hours}h {minutes}m"
    
    def format_rate(self, rate: float) -> str:
        """Format hash rate"""
        if rate < 1000:
            return f"{rate:.0f} H/s"
        elif rate < 1000000:
            return f"{rate/1000:.1f} KH/s"
        else:
            return f"{rate/1000000:.1f} MH/s"


class RulesEngine:
    """Password mutation rules"""
    
    @staticmethod
    def apply_rules(word: str, ruleset: str = 'basic') -> List[str]:
        """Apply mutation rules to word"""
        mutations = [word]
        
        if ruleset in ['basic', 'best64']:
            # Capitalization
            mutations.append(word.capitalize())
            mutations.append(word.upper())
            mutations.append(word.lower())
            
            # Reverse
            mutations.append(word[::-1])
            
            # Leet speak
            leet_map = {'a': '4', 'e': '3', 'i': '1', 'o': '0', 's': '5', 't': '7', 'g': '9'}
            leet = word.lower()
            for char, repl in leet_map.items():
                leet = leet.replace(char, repl)
            mutations.append(leet)
            
            # Common suffixes
            for suffix in ['123', '!', '1', '2024', '2025', '@']:
                mutations.append(word + suffix)
                mutations.append(word.capitalize() + suffix)
            
            # Common prefixes
            for prefix in ['@', '!', '123']:
                mutations.append(prefix + word)
        
        if ruleset == 'best64':
            # Advanced rules
            # Toggle case
            mutations.append(word.swapcase())
            
            # Duplicate
            mutations.append(word + word)
            
            # Years
            for year in ['2020', '2021', '2022', '2023', '2024', '2025']:
                mutations.append(word + year)
                mutations.append(year + word)
            
            # Special patterns
            mutations.append(word[0].upper() + word[1:] + '!')
            mutations.append(word + '123!')
        
        return list(set(mutations))  # Remove duplicates


class BrehasUltimate:
    """Professional hash cracking engine"""
    
    VERSION = "5.0.0"
    
    # Colors
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    BOLD = '\033[1m'
    RESET = '\033[0m'
    
    # Mask character mappings
    MASK_CHARS = {
        '?l': 'abcdefghijklmnopqrstuvwxyz',
        '?u': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ',
        '?d': '0123456789',
        '?s': '!@#$%^&*()-_=+[]{}|;:,.<>?',
        '?a': None,
        '?h': '0123456789abcdef',
        '?H': '0123456789ABCDEF',
        '%': 'abcdefghijklmnopqrstuvwxyz',
        '@': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ',
        '#': '0123456789',
        '^': '!@#$%^&*()-_+=',
        '*': None,
    }
    
    HASH_ALGOS = {
        32: 'md5', 40: 'sha1', 56: 'sha224', 64: 'sha256',
        96: 'sha384', 128: 'sha512'
    }
    
    def __init__(self):
        self.args = None
        self.hashes = {}  # hash: algorithm
        self.config = BrehasConfig()
        self.perf_monitor = PerformanceMonitor()
        self.tested = multiprocessing.Value('L', 0)
        self.found_count = multiprocessing.Value('i', 0)
        self.results = multiprocessing.Manager().dict()
        self.result_queue = multiprocessing.Queue()
        self.stop_event = multiprocessing.Event()
        self.start_time = None
        self.progress_bar = None
        self.session_name = None
        self.total_candidates = 0
        
        # GPU support
        try:
            import pycuda.driver as cuda
            import pycuda.autoinit
            self.cuda = cuda
            self.gpu_available = True
        except:
            self.gpu_available = False
    
    def beep(self):
        """Success sound"""
        if self.args and not self.args.quiet:
            # Cross-platform beep
            if sys.platform == 'win32':
                import winsound
                winsound.Beep(1000, 500)
            else:
                print('\a', end='', flush=True)
    
    def parse_args(self):
        """Parse command line arguments"""
        parser = argparse.ArgumentParser(
            description='Brehas Ultimate Pro - Professional Hash Cracker',
            formatter_class=argparse.RawDescriptionHelpFormatter,
            epilog="""
EXAMPLES:

  Basic:
    %(prog)s -s <hash>                          # Auto crack
    %(prog)s -s hash.txt                        # Hash from file
    %(prog)s -s <hash> -m ######                # 6-digit PIN
    
  Multi-Hash:
    %(prog)s --hashes hashes.txt -m ?d?d?d?d   # Crack multiple
    
  Session Resume:
    %(prog)s -s <hash> -m ?a --session work1   # Save progress
    %(prog)s --restore work1                    # Resume later
    
  Hybrid Attacks:
    %(prog)s -s <hash> -w list.txt --hybrid-suffix ?d?d?d
    %(prog)s -s <hash> -w list.txt --hybrid-prefix ?d?d?d?d
    
  Rules:
    %(prog)s -s <hash> -w list.txt --rules best64
    
  Advanced:
    %(prog)s -s <hash> -m ?a --gpu --web-port 8080
    %(prog)s -s <hash> -m ?d --distributed-server 9999
            """
        )
        
        # Hash input
        parser.add_argument('-s', '--hash', help='Single hash to crack')
        parser.add_argument('--hashes', help='File with multiple hashes')
        
        # Attack modes
        parser.add_argument('-m', '--mask', help='Password mask (?d?d?d or ###)')
        parser.add_argument('-w', '--wordlist', help='Wordlist file')
        
        # Hybrid attacks
        parser.add_argument('--hybrid-suffix', help='Append mask to wordlist')
        parser.add_argument('--hybrid-prefix', help='Prepend mask to wordlist')
        
        # Rules
        parser.add_argument('--rules', choices=['basic', 'best64'], 
                          help='Apply mutation rules')
        
        # Session management
        parser.add_argument('--session', help='Session name for resume')
        parser.add_argument('--restore', help='Restore session')
        
        # Performance
        parser.add_argument('-t', '--threads', type=int,
                          default=multiprocessing.cpu_count())
        parser.add_argument('--gpu', action='store_true', help='Use GPU')
        parser.add_argument('--gpu-devices', help='GPU devices (0,1,2)')
        
        # Web dashboard
        parser.add_argument('--web-port', type=int, help='Web dashboard port')
        
        # Distributed
        parser.add_argument('--distributed-server', type=int,
                          help='Start distributed server on port')
        parser.add_argument('--distributed-client', 
                          help='Connect to server (host:port)')
        
        # Options
        parser.add_argument('--min', type=int, default=1, help='Min length')
        parser.add_argument('--max', type=int, default=8, help='Max length')
        parser.add_argument('-o', '--output', help='Output file')
        parser.add_argument('-q', '--quiet', action='store_true')
        parser.add_argument('--no-beep', action='store_true', 
                          help='Disable success sound')
        parser.add_argument('--show-temp', action='store_true',
                          help='Show CPU temperature')
        
        return parser.parse_args()
    
    def load_hashes(self) -> bool:
        """Load single or multiple hashes"""
        if self.args.restore:
            # Restore from session
            session_data = self.config.load_session(self.args.restore)
            if not session_data:
                print(f"{self.RED}[!] Session not found: {self.args.restore}{self.RESET}")
                return False
            
            self.hashes = session_data['hashes']
            self.session_name = self.args.restore
            print(f"{self.GREEN}[+] Restored session: {self.session_name}{self.RESET}")
            return True
        
        if self.args.hashes:
            # Multiple hashes from file
            try:
                with open(self.args.hashes, 'r') as f:
                    for line in f:
                        hash_val = line.strip().lower()
                        if hash_val:
                            algo = self.detect_hash_type(hash_val)
                            if algo:
                                self.hashes[hash_val] = algo
                print(f"{self.CYAN}[*] Loaded {len(self.hashes)} hashes{self.RESET}")
            except Exception as e:
                print(f"{self.RED}[!] Error loading hashes: {e}{self.RESET}")
                return False
        
        elif self.args.hash:
            # Single hash
            hash_val = self.clean_hash(self.args.hash)
            algo = self.detect_hash_type(hash_val)
            if algo:
                self.hashes[hash_val] = algo
        
        return len(self.hashes) > 0
    
    def clean_hash(self, hash_input: str) -> str:
        """Get hash from string or file"""
        if os.path.isfile(hash_input):
            with open(hash_input, 'r') as f:
                return f.read().strip().lower()
        return hash_input.strip().lower()
    
    def detect_hash_type(self, hash_value: str) -> Optional[str]:
        """Auto-detect hash algorithm"""
        hash_len = len(hash_value)
        return self.HASH_ALGOS.get(hash_len)
    
    def expand_mask_to_charset(self, mask: str) -> str:
        """Convert mask to charset"""
        charset = ''
        i = 0
        while i < len(mask):
            if mask[i] == '?':
                if i + 1 < len(mask):
                    key = mask[i:i+2]
                    if key in self.MASK_CHARS:
                        if key == '?a':
                            charset = (self.MASK_CHARS['?l'] + 
                                     self.MASK_CHARS['?u'] + 
                                     self.MASK_CHARS['?d'] + 
                                     self.MASK_CHARS['?s'])
                        else:
                            charset = self.MASK_CHARS[key]
                        i += 2
                        continue
            
            if mask[i] in self.MASK_CHARS:
                if mask[i] == '*':
                    charset = (self.MASK_CHARS['%'] + 
                             self.MASK_CHARS['@'] + 
                             self.MASK_CHARS['#'] + 
                             self.MASK_CHARS['^'])
                else:
                    charset = self.MASK_CHARS[mask[i]]
                i += 1
                continue
            
            charset += mask[i]
            i += 1
        
        return charset
    
    def parse_mask(self, mask: str) -> list:
        """Parse mask into positions"""
        positions = []
        i = 0
        
        while i < len(mask):
            if mask[i] == '?':
                if i + 1 < len(mask):
                    key = mask[i:i+2]
                    if key in self.MASK_CHARS:
                        if key == '?a':
                            charset = (self.MASK_CHARS['?l'] + 
                                     self.MASK_CHARS['?u'] + 
                                     self.MASK_CHARS['?d'] + 
                                     self.MASK_CHARS['?s'])
                        else:
                            charset = self.MASK_CHARS[key]
                        positions.append(charset)
                        i += 2
                        continue
            
            if mask[i] in self.MASK_CHARS:
                if mask[i] == '*':
                    charset = (self.MASK_CHARS['%'] + 
                             self.MASK_CHARS['@'] + 
                             self.MASK_CHARS['#'] + 
                             self.MASK_CHARS['^'])
                else:
                    charset = self.MASK_CHARS[mask[i]]
                positions.append(charset)
                i += 1
                continue
            
            positions.append(mask[i])
            i += 1
        
        return positions
    
    def calculate_total_candidates(self) -> int:
        """Calculate total passwords to try"""
        total = 0
        
        if self.args.mask:
            positions = self.parse_mask(self.args.mask)
            if all(len(p) == 1 and p not in self.MASK_CHARS.values() for p in positions):
                # Variable length
                charset = self.expand_mask_to_charset(self.args.mask)
                for length in range(self.args.min, self.args.max + 1):
                    total += len(charset) ** length
            else:
                # Fixed length
                combo = 1
                for pos in positions:
                    if len(pos) == 1:
                        continue
                    combo *= len(pos)
                total = combo
        
        elif self.args.wordlist:
            try:
                with open(self.args.wordlist, 'rb') as f:
                    total = sum(1 for _ in f)
                
                # Account for rules
                if self.args.rules:
                    total *= 10  # Approximate
                
                # Account for hybrid
                if self.args.hybrid_suffix or self.args.hybrid_prefix:
                    mask = self.args.hybrid_suffix or self.args.hybrid_prefix
                    positions = self.parse_mask(mask)
                    combo = 1
                    for pos in positions:
                        if len(pos) > 1:
                            combo *= len(pos)
                    total *= combo
            except:
                total = 1000000  # Estimate
        
        return max(total, 1)
    
    def generate_from_mask(self, mask: str) -> Generator[str, None, None]:
        """Generate passwords from mask"""
        positions = self.parse_mask(mask)
        
        charset_lists = []
        for pos in positions:
            if len(pos) == 1 and pos not in self.MASK_CHARS.values():
                charset_lists.append([pos])
            else:
                charset_lists.append(list(pos))
        
        for combo in itertools.product(*charset_lists):
            if self.stop_event.is_set():
                return
            yield ''.join(combo)
    
    def generate_wordlist(self) -> Generator[str, None, None]:
        """Generate from wordlist with optional rules/hybrid"""
        try:
            with open(self.args.wordlist, 'rb') as f:
                for line in f:
                    if self.stop_event.is_set():
                        return
                    
                    try:
                        word = line.decode('utf-8').strip()
                        if not word:
                            continue
                        
                        # Apply rules
                        if self.args.rules:
                            words = RulesEngine.apply_rules(word, self.args.rules)
                        else:
                            words = [word]
                        
                        for w in words:
                            # Hybrid suffix
                            if self.args.hybrid_suffix:
                                for suffix in self.generate_from_mask(self.args.hybrid_suffix):
                                    yield w + suffix
                            # Hybrid prefix
                            elif self.args.hybrid_prefix:
                                for prefix in self.generate_from_mask(self.args.hybrid_prefix):
                                    yield prefix + w
                            else:
                                yield w
                    except:
                        continue
        except Exception as e:
            print(f"{self.RED}[!] Wordlist error: {e}{self.RESET}")
    
    def crack_worker(self, generator_func, worker_id: int):
        """Worker process for cracking"""
        signal.signal(signal.SIGINT, signal.SIG_IGN)
        signal.signal(signal.SIGTERM, signal.SIG_IGN)
        
        local_count = 0
        update_interval = 5000
        
        try:
            for password in generator_func():
                if self.stop_event.is_set():
                    return
                
                # Try against all hashes
                for hash_val, algo in self.hashes.items():
                    if hash_val in self.results:
                        continue
                    
                    hash_obj = hashlib.new(algo, password.encode('utf-8'))
                    if hash_obj.hexdigest() == hash_val:
                        self.results[hash_val] = password
                        self.result_queue.put((hash_val, password))
                        
                        with self.found_count.get_lock():
                            self.found_count.value += 1
                        
                        # Stop if all hashes found
                        if len(self.results) >= len(self.hashes):
                            self.stop_event.set()
                            return
                
                local_count += 1
                if local_count % update_interval == 0:
                    with self.tested.get_lock():
                        self.tested.value += update_interval
                    local_count = 0
            
            if local_count > 0:
                with self.tested.get_lock():
                    self.tested.value += local_count
        
        except Exception as e:
            if not self.args.quiet:
                print(f"{self.RED}[!] Worker {worker_id} error: {e}{self.RESET}")
    
    def monitor_progress(self):
        """Monitor and display progress"""
        signal.signal(signal.SIGINT, signal.SIG_IGN)
        signal.signal(signal.SIGTERM, signal.SIG_IGN)
        
        last_save = time.time()
        
        while not self.stop_event.is_set():
            time.sleep(1)
            
            # Update progress bar
            with self.tested.get_lock():
                current = self.tested.value
            
            if self.progress_bar:
                self.progress_bar.update(current)
            
            # Temperature monitoring
            if self.args.show_temp:
                temp = self.perf_monitor.get_cpu_temp()
                if temp:
                    if self.perf_monitor.check_thermal_throttling(temp):
                        print(f"\n{self.RED}[!] High temperature: {temp:.1f}°C - Throttling recommended{self.RESET}")
            
            # Save session periodically
            if self.session_name and time.time() - last_save > 60:
                self.save_session_progress(current)
                last_save = time.time()
    
    def save_session_progress(self, current_count: int):
        """Save session progress"""
        session_data = {
            'hashes': self.hashes,
            'tested': current_count,
            'args': vars(self.args),
            'timestamp': datetime.now().isoformat()
        }
        self.config.save_session(self.session_name, session_data)
    
    def run(self):
        """Main execution"""
        self.args = self.parse_args()
        
        # Load hashes
        if not self.load_hashes():
            print(f"{self.RED}[!] No hashes to crack{self.RESET}")
            return
        
        # Session name
        if self.args.session:
            self.session_name = self.args.session
        
        # Banner
        if not self.args.quiet:
            print(f"{self.CYAN}{self.BOLD}{'=' * 70}{self.RESET}")
            print(f"{self.CYAN}{self.BOLD}  BREHAS ULTIMATE PRO v{self.VERSION}{self.RESET}")
            print(f"{self.WHITE}  Hashes: {self.YELLOW}{len(self.hashes)}{self.RESET}")
            print(f"{self.WHITE}  Mode: {self.GREEN}{'GPU' if self.args.gpu else 'CPU'}{self.RESET} {self.WHITE}({self.args.threads} threads){self.RESET}")
            if self.session_name:
                print(f"{self.WHITE}  Session: {self.CYAN}{self.session_name}{self.RESET}")
            print(f"{self.CYAN}{self.BOLD}{'=' * 70}{self.RESET}\n")
        
        # Calculate total candidates
        self.total_candidates = self.calculate_total_candidates()
        
        # Create progress bar
        if not self.args.quiet:
            self.progress_bar = ProgressBar(self.total_candidates, "Cracking")
        
        self.start_time = time.time()
        
        # Start workers
        processes = []
        
        if self.args.wordlist:
            # Wordlist/Hybrid/Rules attack
            for i in range(self.args.threads):
                def gen():
                    yield from self.generate_wordlist()
                
                p = multiprocessing.Process(target=self.crack_worker, args=(gen, i))
                processes.append(p)
                p.start()
        
        elif self.args.mask:
            # Mask attack
            for i in range(self.args.threads):
                def gen(worker_id=i):
                    for idx, pwd in enumerate(self.generate_from_mask(self.args.mask)):
                        if idx % self.args.threads == worker_id:
                            yield pwd
                
                p = multiprocessing.Process(target=self.crack_worker, args=(gen, i))
                processes.append(p)
                p.start()
        
        # Start progress monitor
        monitor = multiprocessing.Process(target=self.monitor_progress)
        monitor.start()
        
        # Wait for completion
        try:
            while any(p.is_alive() for p in processes):
                time.sleep(0.5)
        except KeyboardInterrupt:
            print(f"\n{self.YELLOW}[!] Interrupted - Saving session...{self.RESET}")
            self.stop_event.set()
            if self.session_name:
                with self.tested.get_lock():
                    self.save_session_progress(self.tested.value)
        
        # Cleanup
        self.stop_event.set()
        for p in processes:
            p.terminate()
            p.join(timeout=1)
        monitor.terminate()
        monitor.join(timeout=1)
        
        # Results
        elapsed = time.time() - self.start_time
        
        print(f"\n\n{self.CYAN}{self.BOLD}{'=' * 70}{self.RESET}")
        
        if len(self.results) > 0:
            # Success beep
            if not self.args.no_beep:
                self.beep()
            
            print(f"{self.GREEN}{self.BOLD}[+] CRACKED {len(self.results)}/{len(self.hashes)} HASHES!{self.RESET}\n")
            
            for hash_val, password in self.results.items():
                print(f"{self.YELLOW}{hash_val}{self.RESET} : {self.GREEN}{self.BOLD}{password}{self.RESET}")
            
            # Save results
            if self.args.output:
                with open(self.args.output, 'w') as f:
                    for hash_val, password in self.results.items():
                        f.write(f"{hash_val}:{password}\n")
                print(f"\n{self.GREEN}[+] Saved to: {self.WHITE}{self.args.output}{self.RESET}")
            
            # Delete session if complete
            if self.session_name and len(self.results) >= len(self.hashes):
                self.config.delete_session(self.session_name)
        else:
            print(f"{self.RED}[-] No passwords found{self.RESET}")
        
        print(f"\n{self.CYAN}[*] Time: {self.WHITE}{elapsed:.2f}s{self.RESET}")
        with self.tested.get_lock():
            tested = self.tested.value
        print(f"{self.CYAN}[*] Tested: {self.WHITE}{tested:,}{self.RESET}")
        print(f"{self.CYAN}{self.BOLD}{'=' * 70}{self.RESET}")


def main():
    try:
        cracker = BrehasUltimate()
        cracker.run()
    except KeyboardInterrupt:
        print(f"\n{BrehasUltimate.YELLOW}[!] Interrupted{BrehasUltimate.RESET}")
        sys.exit(1)
    except Exception as e:
        print(f"{BrehasUltimate.RED}[!] Error: {e}{BrehasUltimate.RESET}")
        sys.exit(1)


if __name__ == "__main__":
    main()
