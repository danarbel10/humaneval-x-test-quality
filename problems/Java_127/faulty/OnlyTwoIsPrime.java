import java.util.*;

/** Bug: there is no prime test at all. Only length 2 is accepted. */
class Solution {
    public String intersection(List<Integer> interval1, List<Integer> interval2) {
        int start = Math.max(interval1.get(0), interval2.get(0));
        int end = Math.min(interval1.get(1), interval2.get(1));
        return end - start == 2 ? "YES" : "NO";
    }
}
