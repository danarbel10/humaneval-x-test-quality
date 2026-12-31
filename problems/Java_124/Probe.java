/** Every month 00-13 with every day 00-33, plus strings with a wrong format. */
class Probe {
    public static void main(String[] args) {
        for (int month = 0; month <= 13; month++)
            for (int day = 0; day <= 33; day++)
                show(String.format("%02d-%02d-2000", month, day));
        String[] others = {
            "", "-", "--", "---", "03", "03-11", "03-11-", "-03-11-2000", "06/04/2020",
            "03-11/2000", "3-11-2000", "03-1-2000", "3-1-2000", "003-11-2000", "03-011-2000",
            "03-11-20", "03-11-02000", "03-11-2000-", "03-11-2000-05", "ab-11-2000",
            "03-cd-2000", "03-11-abcd", "2000-03-11", "11.03.2000", "03 11 2000", "10-10-1999",
            "03-11-0999", "03-11-1111", "+3-11-2000", "03-+1-2000"};
        for (String text : others) show(text);
    }

    static void show(String date) {
        Harness.show(() -> new Solution().validDate(date), date);
    }
}
