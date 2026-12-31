class ExtraTests {
    static void check(String input, boolean expected) {
        if (new Solution().isNested(input) != expected) {
            throw new AssertionError(input + " should be " + expected);
        }
    }

    public static void main(String[] args) {
        check("[[][]", true);       // nested, but no "]]" next to each other
        check("[][]]", true);       // nested, but no "[[" next to each other
        check("[][][]", true);      // first "[", second "[" and two later "]" are nested
        check("]][[", false);
        check("[", false);
    }
}
