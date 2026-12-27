public class Errors{
    public static int total(int[] values) {
        int sum = 0;
        for (int v : values) {
            sum += v;
        }
        return sum;
    }
    public static String label(int n) {
        String s ="oo";
        char u='p';
        return s + u;
    }
    public static int check(int x) {
        if (x > 0) {
            return 1;
        }
    }
}