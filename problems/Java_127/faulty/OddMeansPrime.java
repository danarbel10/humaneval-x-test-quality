import java.util.*;

/** Bug: treats every odd length as prime, so 9, 15, 21... are wrong. */
class Solution {
    public String intersection(List<Integer> interval1, List<Integer> interval2) {
        int start = Math.max(interval1.get(0), interval2.get(0));
        int end = Math.min(interval1.get(1), interval2.get(1));
        int length = end - start;
        return length == 2 || (length > 2 && length % 2 == 1) ? "YES" : "NO";
    }
}
