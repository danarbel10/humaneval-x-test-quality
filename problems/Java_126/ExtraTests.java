import java.util.*;

class ExtraTests {
    static void check(boolean expected, Integer... values) {
        if (new Solution().isSorted(new ArrayList<>(Arrays.asList(values))) != expected) {
            throw new AssertionError(Arrays.toString(values) + " should be " + expected);
        }
    }

    public static void main(String[] args) {
        check(false, 2, 2, 2);          // the list is one triple
        check(false, 1, 2, 2, 2);       // triple at the end
        check(false, 2, 2, 2, 3);       // triple at the start
        check(true, 2, 2);              // exactly two is allowed
        check(false, 2, 1);             // shortest unsorted list
        check(true, 1, 1, 2, 2);
    }
}
