"""Known fixes.  Each rule: id, regex on the failing log, action, why.

Actions (value may use groups as {0}, {1}):
  recipe  sed-like change to the porter's copy of the recipe: (pattern, replacement)
  env     (VARIABLE, words to append)
  dep     illumos packages to install (pkgsrc names)
  header  (HEADER)          force-include, for a function that lost its prototype
  jobs    build with one job
A rule never edits the package's own source; that is what patches/ is for.
'review' marks rules whose result a person should look at even if it builds.
"""

HEADERS = {  # functions old code calls without a prototype -> header
    'strings.h': 'index rindex bzero bcopy bcmp strcasecmp strncasecmp ffs',
    'string.h': 'strlen strcmp strncmp strcpy strncpy strcat strchr strrchr strstr memcpy memset memmove memcmp strdup strerror strtok',
    'stdlib.h': 'exit malloc free calloc realloc atoi atol getenv abort qsort abs system strtol strtoul putenv',
    'unistd.h': 'read write close getpid getuid geteuid getgid unlink fork execv execvp execl dup dup2 pipe access lseek sleep usleep isatty gethostname getppid _exit',
    'stdio.h': 'printf fprintf sprintf snprintf puts',
    'sys/wait.h': 'wait waitpid', 'ctype.h': 'isspace isdigit isalpha isupper tolower toupper',
    'time.h': 'time localtime strftime', 'math.h': 'floor ceil sqrt pow',
    'alloca.h': 'alloca', 'sys/stat.h': 'mkdir chmod umask fchmod',
    'sys/ioctl.h': 'ioctl', 'stropts.h': 'isastream', 'glib/gstdio.h': 'g_unlink g_stat g_lstat g_remove g_rename g_open g_fopen g_mkdir g_rmdir g_access g_chmod g_utime',
    'locale.h': 'setlocale', 'libintl.h': 'gettext dgettext bindtextdomain textdomain',
    'fcntl.h': 'open fcntl creat', 'signal.h': 'kill signal', 'grp.h': 'initgroups getgrnam getgrgid setgroups',
}
PROTO = '|'.join(sorted({f for v in HEADERS.values() for f in v.split()}, key=len, reverse=True))

SOCKET = 'socket|connect|bind|listen|accept|setsockopt|getsockopt|getsockname|getpeername|recvmsg|sendmsg|socketpair|shutdown|send|recv|sendto|recvfrom'
NSL = 'gethostbyname|gethostbyaddr|getaddrinfo|getnameinfo|freeaddrinfo|gai_strerror|inet_addr|inet_ntoa|inet_pton|inet_ntop|inet_aton|getservbyname|if_nametoindex'

# missing header -> pkgsrc package
HEADER_PKG = {'popt.h': 'popt', 'gcrypt.h': 'libgcrypt', 'ltdl.h': 'libltdl', 'X11/extensions/': 'xorgproto',
              'krb5.h': 'mit-krb5', 'gpg-error.h': 'libgpg-error'}

# missing pkg-config module -> pkgsrc package, where the names differ
PC_PKG = {'xproto': 'xorgproto', 'kbproto': 'xorgproto', 'renderproto': 'xorgproto', 'xextproto': 'xorgproto', 'atk': 'at-spi2-core',
          'inputproto': 'xorgproto', 'randrproto': 'xorgproto', 'fixesproto': 'xorgproto', 'damageproto': 'xorgproto', 'xrandr': 'libXrandr',
          'sm': 'libSM', 'ice': 'libICE', 'x11': 'libX11', 'xext': 'libXext', 'xtst': 'libXtst', 'xft': 'libXft', 'xi': 'libXi', 'xt': 'libXt',
          'xres': 'libXres', 'xcursor': 'libXcursor', 'xau': 'libXau', 'xscrnsaver': 'libXScrnSaver', 'xxf86vm': 'libXxf86vm', 'gl': 'MesaLib',
          'libgtop-2.0': 'libgtop', 'gnutls': 'gnutls', 'libpulse': 'pulseaudio', 'gdk-pixbuf-2.0': 'gdk-pixbuf2', 'icon-naming-utils': 'icon-naming-utils'}

# names other systems define -> (header) or (value) for illumos
UNDECLARED = {'LC_ALL': 'locale.h', 'LC_MESSAGES': 'locale.h', 'LC_NUMERIC': 'locale.h', 'LC_CTYPE': 'locale.h', 'LC_TIME': 'locale.h',
              'PATH_MAX': 'limits.h', 'INT_MAX': 'limits.h', 'MAXPATHLEN': 'sys/param.h', 'MIN': 'sys/param.h', 'MAX': 'sys/param.h',
              'errno': 'errno.h', 'SIGTERM': 'signal.h', 'SIGKILL': 'signal.h', 'WNOHANG': 'sys/wait.h', 'LOCK_EX': 'sys/file.h',
              'FIONREAD': 'sys/filio.h', 'FIONBIO': 'sys/filio.h', 'TIOCSCTTY': 'sys/ttycom.h', 'M_PI': 'math.h',
              'ACCESSPERMS': '=0777', 'ALLPERMS': '=07777', 'DEFFILEMODE': '=0666', 'NI_IDN': '=0', 'AI_IDN': '=0', 'MNT_DETACH': '=0'}

RULES = [
 # --- linker: illumos ld is not GNU ld
 dict(id='ld-as-needed', re=r"(unrecognized option|unknown option|illegal option).*--?as-needed|--as-needed: No such|-O1,--as-needed",
      recipe=(r"^\s*sed -i -e 's/ -shared / -Wl,-O1,--as-needed.*$", '    :'), why='--as-needed is a GNU ld link-size tweak'),
 dict(id='ld-copy-dt-needed', re=r"copy-dt-needed-entries",
      recipe=(r"^\s*(export )?LDFLAGS\+?=.*--copy-dt-needed-entries.*$", '    :'), why='GNU ld flag; illumos ld resolves differently'),
 dict(id='ld-gnu-flag', re=r"ld: (?:fatal: )?(?:unrecognized|unknown) option '?(--?[\w-]+)",
      recipe=(r"-Wl,{0}(=\S+)?", ''), why='GNU-only linker flag'),
 dict(id='libsocket', re=r"(?:undefined reference to [`'\"]?|^)(?:%s)['\s]" % SOCKET, ctx=r"Undefined\s+first referenced|undefined reference",
      env=('LIBS', '-lsocket -lnsl'), why='sockets live in libsocket on illumos'),
 dict(id='libnsl', re=r"(?:undefined reference to [`'\"]?|^)(?:%s)['\s]" % NSL, ctx=r"Undefined\s+first referenced|undefined reference",
      env=('LIBS', '-lnsl -lsocket'), why='name lookup lives in libnsl on illumos'),
 dict(id='libintl', re=r"(?:undefined reference to [`'\"]?|^)(?:lib)?(?:intl_)?(?:d?c?gettext|bindtextdomain|textdomain|bind_textdomain_codeset)['\s]",
      ctx=r"Undefined\s+first referenced|undefined reference", env=('LIBS', '-lintl'), why='gettext from pkgsrc'),
 dict(id='libm', re=r"(?:undefined reference to [`'\"]?|^)(?:floor|ceil|sqrt|pow|sin|cos|log|exp|rint|fmod|atan2)f?['\s]",
      ctx=r"Undefined\s+first referenced|undefined reference", env=('LIBS', '-lm'), why='libm not linked'),
 dict(id='common', re=r"multiply-defined|multiple definition of", env=('CFLAGS', '-fcommon'),
      why='old C with tentative definitions in headers', review=True),
 dict(id='pic', re=r"relocations remain against allocatable but non-writable", env=('CFLAGS', '-fPIC'), why='shared code must be PIC'),
 dict(id='ld-gnu-flag-src', re=r"ld: (?:fatal: )?(?:unrecognized|unknown) option '?(--?[\w-]+)",
      tree=(r"-Wl,{0}(?:=[^\s'\",]+)?", ''), why='GNU-only linker flag, set by the package'),
 # --- compiler: headers hide things unless asked
 dict(id='posix-pthread', re=r"too many arguments to function '(?:getpwuid_r|getpwnam_r|getgrgid_r|getgrnam_r|sigwait|ctime_r|asctime_r)'",
      env=('CPPFLAGS', '-D_POSIX_PTHREAD_SEMANTICS'), why='illumos keeps the pre-POSIX form by default'),
 dict(id='xopen-msg', re=r"has no member named 'msg_(?:control|controllen|flags)'|'?CMSG_SPACE",
      env=('CPPFLAGS', '-D_XOPEN_SOURCE=600 -D__EXTENSIONS__'), why='XPG sockets are opt-in'),
 dict(id='werror', re=r"\[-Werror(?:=[\w-]+)?\]|all warnings being treated as errors", env=('CFLAGS', '-Wno-error'),
      why='release tarballs should not fail on warnings'),
 dict(id='implicit-int', re=r"\[-Wimplicit-int\]", ctx=r"error:.*\[-Wimplicit-int\]", env=('CFLAGS', '-Wno-error=implicit-int'), why='pre-C99 code'),
 dict(id='incompat-ptr', re=r"error:.*\[-Wincompatible-pointer-types\]", env=('CFLAGS', '-Wno-error=incompatible-pointer-types'),
      why='GCC 14 made this an error', review=True),
 dict(id='proto', re=r"error: implicit declaration of function '(%s)'" % PROTO, header=True, why='prototype not included on illumos'),
 dict(id='undeclared', re=r"error: '(%s)' (?:undeclared|was not declared)" % '|'.join(UNDECLARED), undeclared=True,
      why='defined elsewhere, or not at all, on illumos'),
 dict(id='sh-local', re=r"autogen\.sh\[\d+\].*local: not found", recipe=(r"(?<![\w/ ] )(\s)\./autogen\.sh", r'\1bash ./autogen.sh'),
      why='the script needs bash; /bin/sh is ksh93'),
 dict(id='glib-gir', re=r"Couldn't find include 'G\w+-2\.0\.gir'", dep=['glib2-introspection'], why='glib introspection data is packaged separately'),
 dict(id='am-nls', re=r"undefined or overquoted macro: AM_NLS|cannot stat .*nls\.m4", dep=['gettext-m4'], why='gettext m4 files are packaged separately'),
 # --- configure options
 dict(id='disable-option', re=r"Use --disable-([\w-]+) to disable", recipe=(r"\./configure(?! --disable-{0}\b)", './configure --disable-{0}'),
      why='configure names the option itself'),
 # --- tools and dependencies
 dict(id='parallel', re=r"No rule to make target .*(?:\.h|\.c)'|\.lo' is not a valid libtool object", jobs=True, why='makefile is not parallel-safe'),
 dict(id='xml-parser', re=r"XML::Parser perl module is required", dep=['p5-XML-Parser'], why='intltool needs it'),
]
