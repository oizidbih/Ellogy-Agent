# Claude Instructions

## Important Rules

### Think Before Acting
**ALWAYS think through problems and plan your approach before making any changes.**

1. **Analyze the Problem**: Understand what is actually happening and what the root cause might be
2. **Plan the Solution**: Think through what you want to do and why
3. **Consider Alternatives**: Are there different approaches that might be better?
4. **Then Act**: Only after thinking through the problem, make targeted changes

**Do NOT immediately start coding/changing files when you see an error. Stop, think, analyze, then act.**

### Systematic Problem-Solving Approach
**MANDATORY: Use this systematic approach for any bug/issue fixing:**

1. **Root Cause Analysis**:
   - Thoroughly investigate and understand the actual problem
   - Identify ALL potential root causes (not just the first obvious one)
   - Use tools to gather evidence (logs, file analysis, process inspection)

2. **Solution Planning**:
   - Create multiple potential solutions ranked by likelihood of success
   - For each solution, identify:
     - Exactly what files/lines will be changed
     - Expected impact and side effects
     - How to test if the solution worked
     - How to revert if the solution fails

3. **Systematic Testing**:
   - Test ONE solution at a time
   - Make minimal, targeted changes for each test
   - Set clear success/failure criteria (be specific)
   - Test for adequate time to confirm results
   - **IMMEDIATELY revert changes if solution doesn't work**
   - Document what was tried and why it failed

4. **Iterative Approach**:
   - If Solution A fails, revert completely and try Solution B
   - Never stack multiple potential fixes without testing each individually
   - Keep detailed notes of what has been tried

**This approach prevents making problems worse and ensures systematic problem resolution.**

### Other Guidelines
- Work within the conda environment `dra` when specified
- Check if dependencies and paths are properly configured before assuming import issues
- Understand the existing system architecture before making changes