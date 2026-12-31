import java.util.*;

class ExtraTests {
    static void check(String expected, int a, int b, int c, int d) {
        String actual = new Solution().intersection(Arrays.asList(a, b), Arrays.asList(c, d));
        if (!expected.equals(actual)) {
            throw new AssertionError("overlap of length " + (Math.min(b, d) - Math.max(a, c)));
        }
    }

    public static void main(String[] args) {
        check("YES", 0, 3, 0, 10);      // smallest odd prime
        check("NO", 0, 4, 0, 10);       // smallest composite
        check("YES", 0, 5, -5, 10);
        check("NO", 0, 9, 0, 10);       // odd but not prime
        check("YES", 1, 14, 0, 20);     // 13
        check("NO", 0, 25, 0, 30);      // square of a prime
        check("NO", 0, 1, 5, 9);        // far apart, first before second
    }
}
