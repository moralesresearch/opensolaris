"""Each rule must match a sample of the message it is for: python3 test_rules.py"""
import re
from rules import RULES
S = {
 'ld-gnu-flag-src': "ld: fatal: unrecognized option '--gc-sections'", 'undeclared': "error: 'ACCESSPERMS' undeclared (first use",
 'sh-local': "./autogen.sh[30]: .[100]: local: not found [No such file", 'glib-gir': "Couldn't find include 'Gio-2.0.gir' (search",
 'am-nls': "error: undefined or overquoted macro: AM_NLS",
 'ld-as-needed': "ld: fatal: unrecognized option '--as-needed'",
 'ld-copy-dt-needed': "ld: fatal: unrecognized option '--copy-dt-needed-entries'",
 'ld-gnu-flag': "ld: fatal: unrecognized option '--no-undefined'",
 'libsocket': "Undefined\t\t\tfirst referenced\n symbol\nsocket      foo.o", 'libnsl': "Undefined  first referenced\ngethostbyname   foo.o",
 'libintl': "Undefined  first referenced\nbindtextdomain   foo.o", 'libm': "x.o: undefined reference to `floor'",
 'common': "ld: fatal: symbol 'x' is multiply-defined:", 'pic': "ld: fatal: relocations remain against allocatable but non-writable sections",
 'posix-pthread': "error: too many arguments to function 'getpwuid_r'", 'xopen-msg': "error: 'struct msghdr' has no member named 'msg_control'",
 'werror': "error: unused variable 'x' [-Werror=unused-variable]", 'implicit-int': "a.c:1: error: return type defaults to 'int' [-Wimplicit-int]",
 'incompat-ptr': "a.c:1: error: x [-Wincompatible-pointer-types]", 'proto': "a.c:1:2: error: implicit declaration of function 'strcasecmp'",
 'disable-option': "configure: error: -Bsymbolic requested but not supported by ld. Use --disable-Bsymbolic to disable",
 'parallel': "gmake: *** No rule to make target 'foo.h', needed by 'x'", 'xml-parser': "configure: error: XML::Parser perl module is required for intltool"}
for r in RULES:
    s = S[r['id']]
    assert re.search(r['re'], s, re.M) and re.search(r.get('ctx', ''), s), r['id']
    assert sum(k in r for k in ('recipe', 'env', 'dep', 'header', 'jobs', 'tree', 'undeclared')) == 1, r['id']
print(len(RULES), 'rules ok')
