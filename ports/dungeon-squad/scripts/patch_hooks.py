#!/usr/bin/env python3
import os

p = ("/home/wang/portmaster-unity/runtime/thirdparty/libhybris/hybris/common/hooks.c")
s = open(p, encoding="utf-8").read()
if "ua_progname_storage" not in s:
    s = s.replace(
        "HOOK_TO(__progname, &program_invocation_name),",
        "HOOK_TO(__progname, &ua_progname_storage),")
    # define it before the table: insert right after the first '#include <string.h>' if present
    anchor = '#include <string.h>'
    if anchor in s:
        s = s.replace(anchor, anchor + '\nstatic char *ua_progname_storage = (char *)"ua_host";', 1)
    else:
        s = 'static char *ua_progname_storage = (char *)"ua_host";\n' + s
    open(p, "w", encoding="utf-8").write(s)
    print("patched hooks.c")
else:
    print("already patched")
