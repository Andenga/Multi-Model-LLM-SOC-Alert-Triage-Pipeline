true_positive  : the alert fires on activity that is part of the demonstrated attack
                 (the command, process or registry change the technique describes).
false_positive : the alert fires on ordinary system or admin activity, even inside an
                 attack file. A generic 'svchost started' alert in an attack sample is
                 noise, not a true positive.
ambiguous      : you cannot tell after a reasonable look. Excluded from metrics, but
                 counted and reported.
