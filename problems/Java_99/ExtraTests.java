class ExtraTests {
    static void check(String value, int expected) {
        int actual = new Solution().countUpper(value);
        if (actual != expected) {
            throw new AssertionError(value + " returned " + actual);
        }
    }

    public static void main(String[] args) {
        check("15.7", 16);          // fraction above one half
        check("-15.7", -16);
        check("-15.3", -15);
        check("0.5", 1);            // tie next to zero
        check("-0.5", -1);
        check("-14.50", -15);       // tie with a trailing zero
        check("-3.500", -4);        // several trailing zeros
        check("20", 20);            // zero at the end, but no decimal point
        check("7.0", 7);
        check("5", 5);              // a single character
    }
}
