"""ShopDesk: a customer-support agent for a small online store."""

import os

# Pydantic AI prints a banner and checks PyPI for updates on first use.
# Neither is wanted in a CLI, in tests or in evals, so turn both off by default.
os.environ.setdefault("PYDANTIC_AI_NO_BANNER", "1")
os.environ.setdefault("PYDANTIC_AI_NO_VERSION_CHECK", "1")


# numpy's OpenBLAS reserves a buffer per CPU thread when it loads; on this low-memory
# machine that failed ("Memory allocation still failed"). Our vectors are tiny (52 x 256),
# so one thread costs nothing. Must run before numpy is first imported.
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
