class ExtraTests {
    static void check(String date, boolean expected) {
        if (new Solution().validDate(date) != expected) {
            throw new AssertionError(date + " should be " + expected);
        }
    }

    public static void main(String[] args) {
        int[] days = {31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31};
        for (int month = 1; month <= 12; month++) {         // borders of every month
            int last = days[month - 1];
            check(String.format("%02d-00-2000", month), false);
            check(String.format("%02d-01-2000", month), true);
            check(String.format("%02d-%02d-2000", month, last), true);
            check(String.format("%02d-%02d-2000", month, last + 1), false);
        }
        check("00-10-2000", false);
        check("13-10-2000", false);
        check("06/04/2020", false);         // example from the prompt
        check("ab-11-2000", false);
        check("03-cd-2000", false);
        check("03-11-abcd", false);
        check("03-11-0999", true);          // year with a leading zero
        check("03-11-1111", true);          // year with repeated digits
    }
}
