import java.util.*;

/** Bug: once the range starts at 8 or below, it returns all four digits. */
class Solution {
    public List<Integer> generateIntegers(int a, int b) {
        if (Math.min(a, b) > 8) {
            return new ArrayList<>();
        }
        return Arrays.asList(2, 4, 6, 8);
    }
}
