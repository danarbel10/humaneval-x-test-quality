/** Bug: handles .5 correctly, but cuts every other fraction (15.7 becomes 15). */
class Solution {
    public int countUpper(String value) {
        double number = Double.parseDouble(value);
        double fraction = Math.abs(number % 1);
        if (fraction == 0.5) {
            return (int) (number + Math.signum(number) * 0.5);
        }
        return (int) number;
    }
}
