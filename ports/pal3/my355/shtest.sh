unset foo
(: ${foo%%bar}) 2>/dev/null; echo E1=$?
(: ${foo?}) 2>/dev/null; echo E2=$?
