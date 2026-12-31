/** Written from the four rules in the prompt only. */
class Solution {
    public boolean validDate(String date) {
        if (!date.matches("[0-9]{2}-[0-9]{2}-[0-9]{4}")) {      // rules 1 and 4: mm-dd-yyyy
            return false;
        }
        int month = Integer.parseInt(date.substring(0, 2));
        int day = Integer.parseInt(date.substring(3, 5));
        int[] days = {0, 31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31};
        return month >= 1 && month <= 12 && day >= 1 && day <= days[month];
    }
}
