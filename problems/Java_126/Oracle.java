import java.util.*;

/** Written from the prompt only: ascending, and no number appears 3+ times. */
class Solution {
    public boolean isSorted(List<Integer> lst) {
        Map<Integer, Integer> count = new HashMap<>();
        int previous = Integer.MIN_VALUE;
        for (int value : lst) {             // int, so values are compared
            if (value < previous) {
                return false;
            }
            if (count.merge(value, 1, Integer::sum) > 2) {
                return false;
            }
            previous = value;
        }
        return true;
    }
}
