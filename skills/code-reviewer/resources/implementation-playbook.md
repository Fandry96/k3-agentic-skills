# Code Review Implementation Playbook

## 1. Core Review Dimensions
When conducting thorough production code reviews, evaluate code against these six standard dimensions:

1. **Correctness & Edge Cases**:
   - Boundary condition handling (null/empty inputs, divide-by-zero, off-by-one errors)
   - Resource leaks (unclosed sockets, file descriptors, hanging child processes)
   - Concurrency & race conditions (deadlocks, thread safety, state desynchronization)

2. **Security & Vulnerability Screening**:
   - Injection prevention (command injection via `shell=True`, SQL injection, XSS)
   - Path traversal defenses (rejecting `..`, `/`, `\` in user-specified filenames)
   - Insecure deserialization (blocking untrusted `pickle.load` via whitelists)
   - Secret hygiene (zero hardcoded API keys, bearer tokens, or sensitive credentials)

3. **Error Handling & Resiliency**:
   - Specific exception types instead of bare `except:` clauses
   - Tool execution boundary protection (preventing tool handler errors from crashing host loops)
   - Sensible fallbacks and user-friendly error messages

4. **Performance & Scalability**:
   - Algorithm efficiency (preferring O(N) partitioning over O(N log N) sorting for top-K queries)
   - Memory footprint (streaming large files rather than loading entire payloads into memory)
   - Network & I/O latency (connection reuse, caching, async concurrency)

5. **Type Safety & Maintainability**:
   - Complete PEP 484 type annotations on all function signatures
   - Clear PEP 257 docstrings explaining inputs, outputs, and side effects
   - Removal of dead code, unused variables, and orphaned imports

6. **Test Coverage & Verification**:
   - Automated unit and regression assertions for new functionality
   - Environment-resilient tests (using `Path.home()` rather than hardcoded usernames)
   - Verification before completion (`py_compile` and test runner execution)

## 2. Pull Request Review Checklist
- [ ] Code compiles cleanly without syntax warnings
- [ ] All automated test suites pass without regression
- [ ] No hardcoded secrets or environment credentials
- [ ] Public and private API contracts documented
- [ ] Git commit message follows Conventional Commits format
