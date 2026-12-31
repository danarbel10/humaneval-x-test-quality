import java.util.*;

class ExtraTests {
    static void check(int a, int b, Integer... expected) {
        List<Integer> actual = new Solution().generateIntegers(a, b);
        if (!actual.equals(Arrays.asList(expected))) {
            throw new AssertionError("(" + a + ", " + b + ") returned " + actual);
        }
    }

    public static void main(String[] args) {
        check(4, 6, 4, 6);          // range inside 2..8
        check(6, 4, 4, 6);          // the same range, reversed
        check(2, 7, 2, 4, 6);       // odd upper bound
        check(8, 8, 8);             // single value
        check(1, 1);                // below the first even digit
        check(10, 14);              // example from the prompt
        check(9, 12);               // starts just above the last digit
    }
}
