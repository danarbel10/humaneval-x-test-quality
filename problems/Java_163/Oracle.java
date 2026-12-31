import java.util.*;

/** Written from the prompt only: the even digits (2,4,6,8) between a and b. */
class Solution {
    public List<Integer> generateIntegers(int a, int b) {
        List<Integer> result = new ArrayList<>();
        for (int digit : new int[] {2, 4, 6, 8}) {
            if (Math.min(a, b) <= digit && digit <= Math.max(a, b)) {
                result.add(digit);
            }
        }
        return result;
    }
}
