/** Bug: there is no rule for February, so 02-30 and 02-31 are accepted. */
class Solution {
    public boolean validDate(String date) {
        if (!date.matches("[0-9]{2}-[0-9]{2}-[0-9]{4}")) {
            return false;
        }
        int month = Integer.parseInt(date.substring(0, 2));
        int day = Integer.parseInt(date.substring(3, 5));
        boolean shortMonth = month == 4 || month == 6 || month == 9 || month == 11;
        return month >= 1 && month <= 12 && day >= 1 && day <= (shortMonth ? 30 : 31);
    }
}
