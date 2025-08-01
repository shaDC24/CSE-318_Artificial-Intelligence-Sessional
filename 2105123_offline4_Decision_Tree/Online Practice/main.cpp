#include <iostream>
#include <fstream>
#include <vector>
#include <sstream>
#include <algorithm>
#include <random>
#include <unordered_map>
#include <string>
#include <iomanip>
#include <chrono>
#include <cmath>
#include "DECISION_TREE.cpp"

using namespace std;
using namespace std::chrono;

#define ITERATIONS 20
#define SPLIT_RATIO 0.8

#define C2_ONLINE 0
#define A2_ONLINE 0
#define B1_ONLINE 0

/*int index=-1;*/
vector<string>to_process;

class CrossValidator {
private:
    DECISION_TREE& dt;
    
public:
    CrossValidator(DECISION_TREE& decision_tree) : dt(decision_tree) {}
    
    double k_fold_cross_validation(string y_attribute,const vector<unordered_map<string,string>>& data,  int k = 5) {
        check_out<<SPLITTING<<endl;
        
        if(data.empty() || k <= 1) {
            cout << "Invalid data or k value for cross-validation!" << endl;
            return 0.0;
        }
        
        if(k > data.size()) {
            cout << "K cannot be larger than dataset size! Using k = " << data.size() << endl;
            k = data.size();
        }
        
        check_out << "\n=== " << k << "-FOLD CROSS-VALIDATION ===" << endl;
        check_out << "Dataset size: " << data.size() << " samples" << endl;
        check_out << "Target attribute: " << y_attribute << endl;
        vector<unordered_map<string,string>> shuffled_data = data;
        random_shuffle(shuffled_data.begin(), shuffled_data.end());
        int fold_size = data.size() / k;
        int remaining = data.size() % k; 
        
        vector<double> fold_accuracies;
        double total_accuracy = 0.0;
        
        check_out << "\nRunning " << k << " folds..." << endl;
        check_out << "Fold\tTrain Size\tTest Size\tAccuracy" << endl;
        check_out << "----\t----------\t---------\t--------" << endl;
        
        for(int fold = 0; fold < k; fold++) {
            
            int start_idx = fold * fold_size;
            int end_idx = start_idx + fold_size;
            if(fold < remaining) {
                start_idx += fold;
                end_idx = start_idx + fold_size + 1;
            } else {
                start_idx += remaining;
                end_idx = start_idx + fold_size;
            }
            
            vector<unordered_map<string,string>> train_data;
            vector<unordered_map<string,string>> test_data;
            
            for(int i = 0; i < shuffled_data.size(); i++) {
                if(i >= start_idx && i < end_idx) {
                    test_data.push_back(shuffled_data[i]);
                } else {
                    train_data.push_back(shuffled_data[i]);
                }
            }
            
            bool training_success = dt.fit(y_attribute,train_data);
            if(!training_success) {
                check_out << "Failed to train model for fold " << (fold + 1) << endl;
                continue;
            }
            double fold_accuracy = dt.evaluate_correct_prediction(test_data);
            fold_accuracies.push_back(fold_accuracy);
            total_accuracy += fold_accuracy;
            
            check_out << (fold + 1) << "\t" 
                 << train_data.size() << "\t\t" 
                 << test_data.size() << "\t\t" 
                 << fixed << setprecision(4) << (fold_accuracy * 100) << "%" << endl;
        }
        
        double mean_accuracy = total_accuracy / k;
        double variance = 0.0;
        for(double acc : fold_accuracies) {
            variance += (acc - mean_accuracy) * (acc - mean_accuracy);
        }
        double std_deviation = sqrt(variance / k);
        
        check_out << "\n=== CROSS-VALIDATION RESULTS ===" << endl;
        check_out << "Mean Accuracy: " << fixed << setprecision(4) << (mean_accuracy * 100) << "%" << endl;
        check_out << "Standard Deviation: " << fixed << setprecision(4) << (std_deviation * 100) << "%" << endl;
        check_out << "Min Accuracy: " << fixed << setprecision(4) << (*min_element(fold_accuracies.begin(), fold_accuracies.end()) * 100) << "%" << endl;
        check_out << "Max Accuracy: " << fixed << setprecision(4) << (*max_element(fold_accuracies.begin(), fold_accuracies.end()) * 100) << "%" << endl;
        check_out << "\nFold Accuracies: ";
        for(int i = 0; i < fold_accuracies.size(); i++) {
            check_out<< fixed << setprecision(2) << (fold_accuracies[i] * 100) << "%";
            if(i < fold_accuracies.size() - 1) 
            check_out << ", ";
        }
        check_out << endl;
        
        return mean_accuracy;
    }
    
    void compare_criteria_with_cv(const vector<unordered_map<string,string>>& data, 
                                  const string& y_attribute, int k = 5) {
        
        vector<string> criteria_list = {"IG", "IGR", "NWIG", "GINI"};
        
        cout << "\n=== COMPARING CRITERIA WITH " << k << "-FOLD CV ===" << endl;
        cout << "Criteria\tMean Accuracy\tStd Dev" << endl;
        cout << "--------\t-------------\t-------" << endl;
        
        for(const string& criterion : criteria_list) {
            cout << "\nTesting with " << criterion << " criterion..." << endl;
            dt.set_criteria(criterion);
            
            double mean_acc = k_fold_cross_validation(y_attribute,data, k);
            cout << criterion << "\t\t" << fixed << setprecision(4) 
                 << (mean_acc * 100) << "%\t\tSee above" << endl;
        }
    }
    
    // Function to find best max_depth using cross-validation
    int find_best_max_depth(const vector<unordered_map<string,string>>& data, 
                           const string& y_attribute, int k = 5, 
                           int min_depth = 1, int max_depth = 20) 
                           {
        
        cout << "\n=== FINDING BEST MAX_DEPTH WITH CV ===" << endl;
        cout << "Testing depths from " << min_depth << " to " << max_depth << endl;
        
        double best_accuracy = 0.0;
        int best_depth = min_depth;
        
        cout << "\nDepth\tMean Accuracy" << endl;
        cout << "-----\t-------------" << endl;
        
        for(int depth = min_depth; depth <= max_depth; depth++) {
            dt.set_max_depth(depth);
            double accuracy = k_fold_cross_validation(y_attribute,data);
            
            cout << depth << "\t" << fixed << setprecision(4) 
                 << (accuracy * 100) << "%" << endl;
            
            if(accuracy > best_accuracy) {
                best_accuracy = accuracy;
                best_depth = depth;
            }
        }
        
        cout << "\nBest max_depth: "<< best_depth 
             << " with accuracy: " << fixed << setprecision(4) 
             << (best_accuracy * 100) << "%" << endl;
        
        return best_depth;
    }
};

class TAKING_INPUT_DATA_SET {
    int rows, columns;
    vector<string> attribute_list;
    vector<vector<string>> data;
    
public:
    TAKING_INPUT_DATA_SET() 
    {
        this->rows = 0;
        this->columns = 0;
    }
    
    bool is_first_row_contain_numeric_data(string& str)
     {
        if (str.empty()) return false;
        
        stringstream ss(str);
        string field;
        int numeric_count = 0, total_count = 0;
        
        while (getline(ss, field, ',')) 
        {
            field.erase(0, field.find_first_not_of(" \t\r\n"));
            field.erase(field.find_last_not_of(" \t\r\n") + 1);
            
            total_count++;
            bool is_numeric = true;
            
            for (char c : field) 
            {
                if (!isdigit(c) && c != '.' && c != '-' && c != '+')
                 {
                    is_numeric = false;
                    break;
                }
            }
            
            if (is_numeric && !field.empty()) 
            {
                numeric_count++;
            }
            
            attribute_list.push_back(field);
        }
        
        if (PRINT) 
        {
            cout << "Total fields: " << total_count << ", Numeric fields: " << numeric_count << endl;
        }
        
        if (numeric_count > 0) 
        {
            attribute_list.clear();
            for (int i = 0; i < total_count; i++) 
            {
                attribute_list.push_back("attr" + to_string(i + 1));
            }
            return true;
        } 
        else 
        {
            if (PRINT) 
            {
                cout << "The headers are: " << endl;
                for (int i = 0; i < attribute_list.size(); i++) 
                {
                    cout << attribute_list[i] << " ";
                }
                cout << endl;
            }
            return false;
        }
    }
    
    vector<string> get_attribute_list() 
    {
        return attribute_list;
    }
};
double max_val=-1000000000.0;
double  min_val=1000000000.0;

vector<string> get_splitted_values(string line) {
    vector<string> values;
    stringstream ss(line);
    string field;
    int f=0;
    
    while (getline(ss, field, ',')) 
    {
        field.erase(0, field.find_first_not_of(" \t\r\n"));
        field.erase(field.find_last_not_of(" \t\r\n") + 1);
        values.push_back(field);
        /*if(f==index)
        {
            to_process.push_back(field);
            max_val=max(max_val,stod(field));
            min_val=min(min_val,stod(field));
            
        }
        f++;*/
        
    }


    
    return values;
}
/*bool isok(vector<string>line)
{
    if(stod(line[index])<min_val+2 || stod(line[index])>max_val-3)
    {
        return false;
    }
    
    check_out<<"########"<<line[index]<<endl;
    
    return true;
}*/


vector<unordered_map<string, string>> convert_to_map_format(const vector<vector<string>>& data, const vector<string>& attributes) 
{
        for(int i=0;i<to_process.size();i++)
    {
        check_out<<to_process[i]<<endl;
    }
    check_out<<max_val<<"............................"<<min_val<<endl;
   
    
    vector<unordered_map<string, string>> dataset;
    
    for (const auto& row : data) {
        if (row.size() == attributes.size()) {
            unordered_map<string, string> instance;
            for (int i = 0; i < attributes.size(); i++) {
               
                instance[attributes[i]] = row[i];
                check_out<<row[i]<<endl;
                
            }
            dataset.push_back(instance);
        }
    }

    

    
    return dataset;
}
void print_results(const string& criterion, int max_depth, const vector<double>& accuracies,  const vector<int>& tree_depths,const vector<int>& node_counts) 
{
    cout << "\nResults for " << criterion << " with max_depth = " << max_depth << endl;
    
    double mean_accuracy = 0;
    double mean_depth = 0, mean_nodes = 0;
    
    for (double acc : accuracies) {
        mean_accuracy += acc;
    }
    mean_accuracy /= accuracies.size();
    for (int depth : tree_depths) {
        mean_depth += depth;
    }
    mean_depth /= tree_depths.size();
    
    for (int nodes : node_counts) {
        mean_nodes += nodes;
    }
    mean_nodes /= node_counts.size();
    
    cout << fixed << setprecision(4);
    cout << "Mean Accuracy: " << mean_accuracy <<  endl;
    cout << "Mean Tree Depth: " << mean_depth << endl;
    cout << "Mean Node Count: " << mean_nodes << endl;
    cout << "Min Accuracy: " << *min_element(accuracies.begin(), accuracies.end()) << endl;
    cout << "Max Accuracy: " << *max_element(accuracies.begin(), accuracies.end()) << endl;
}
class REPORT_GENERATION 
{
    public:
    string dataset_file;
    string criteria;
    int actual_depth;
    int pruning_depth;
    int iteration_count;
    double mean_accuracy;
    double min_accuracy;
    double max_accuracy;
    double mean_tree_depth;
    double mean_node_count;
    int actual_node_count;
    double average_training_time;
    double testing_time;
    int successful_iterations;
};

vector<unordered_map<string, string>> load_dataset(const string& dataset_file, vector<string>& attributes) 
{
    ifstream fin(dataset_file);
    if (!fin.is_open()) {
        cout << "Error opening dataset file: " << dataset_file << endl;
        return vector<unordered_map<string, string>>();
    }
    
    string first_row;
    getline(fin, first_row);
    
    TAKING_INPUT_DATA_SET input_processor;
    bool is_header = !input_processor.is_first_row_contain_numeric_data(first_row);
    attributes = input_processor.get_attribute_list();
    // for(int i=0;i<attributes.size();i++)
    // {
    //     if(attributes[i]=="SepalWidthCm")
    //     {
    //         index=i;
    //         break;
    //     }
    // }
    // cout<<"Index "<<index<<endl;
    
    if (PRINT) {
        cout << "First line is " << (is_header ? "a header." : "data.") << endl;
        cout << "Attributes: ";
        for (const string& attr : attributes) {
            cout << attr << " ";
        }
        cout << endl;
    }
    
    vector<vector<string>> raw_data;
    
    if (!is_header) {
        raw_data.push_back(get_splitted_values(first_row));
    }
    
    string line;
    while (getline(fin, line)) {
        if (!line.empty()) {
            raw_data.push_back(get_splitted_values(line));
        }
    }
    fin.close();
    
    if (raw_data.empty()) {
        cout << "No data found in the dataset." << endl;
        return vector<unordered_map<string, string>>();
    }
    
    return convert_to_map_format(raw_data, attributes);
}

REPORT_GENERATION run_experiment(const string& dataset_file, const string& criterion, int max_depth) 
{
    REPORT_GENERATION result;
    result.dataset_file = dataset_file;
    result.criteria = criterion;
    result.actual_depth = 0;
    result.pruning_depth = max_depth;
    result.iteration_count = ITERATIONS;
    result.successful_iterations = 0;
    
    vector<string> attributes;
    vector<unordered_map<string, string>> dataset = load_dataset(dataset_file, attributes);
    
    if (dataset.empty()) {
        cout << "Failed to load dataset: " << dataset_file << endl;
        return result;
    }
    
    string target_attribute = attributes.back();
    vector<double> accuracies;
    vector<int> tree_depths;
    vector<int> node_counts;
    vector<double> training_times;
    vector<double> testing_times;
    
    random_device rd;
    mt19937 gen(rd());
    
    cout << "\nRun the iteration : " << ITERATIONS << endl;
    cout << "Dataset: " << dataset_file << ", Criterion: " << criterion << ", Max Depth: " << max_depth << endl;
    cout << "Target attribute: " << target_attribute << endl;
    
    for (int iteration = 0; iteration < ITERATIONS; iteration++) {
        shuffle(dataset.begin(), dataset.end(), gen);
        
        int train_size = dataset.size() * SPLIT_RATIO;
        vector<unordered_map<string, string>> train_data(dataset.begin(), dataset.begin() + train_size);
        vector<unordered_map<string, string>> test_data(dataset.begin() + train_size, dataset.end());
        
        DECISION_TREE tree;
        tree.set_criteria(criterion);
        tree.set_max_depth(max_depth);
        
        auto start_train = high_resolution_clock::now();
        bool fit_success = tree.fit(target_attribute, train_data);
        auto end_train = high_resolution_clock::now();
        
        if (!fit_success) {
            cout << "##### Failed to fit decision tree in iteration " << iteration + 1 << endl;
            continue;
        }
        
        double train_time = duration_cast<microseconds>(end_train - start_train).count() / 1000.0; // in milliseconds
        training_times.push_back(train_time);
        auto start_test = high_resolution_clock::now();
        double accuracy = tree.evaluate_correct_prediction(test_data);
        auto end_test = high_resolution_clock::now();
        double test_time = duration_cast<microseconds>(end_test - start_test).count() / 1000.0; // in milliseconds
        testing_times.push_back(test_time);
        accuracies.push_back(accuracy);
        int actual_depth = tree.get_actual_depth();
        int node_count = tree.get_node_count();
        tree_depths.push_back(actual_depth);
        node_counts.push_back(node_count);
        result.successful_iterations++;
        cout << "Iteration " << (iteration + 1) << ": Accuracy = " << fixed << setprecision(4)  << accuracy << ", Depth = " << actual_depth<<endl;// << ", Nodes = " << node_count // << ", Train Time = " << train_time << "ms, Test Time = " << test_time << "ms" << endl;
    }
    if (result.successful_iterations == 0) {
        cout << "##### No successful iterations. Check your dataset and target attribute." << endl;
        return result;
    }
    
    result.mean_accuracy = 0;
    for (double acc : accuracies) 
    result.mean_accuracy += acc;
    result.mean_accuracy /= accuracies.size();
    result.min_accuracy = *min_element(accuracies.begin(), accuracies.end());
    result.max_accuracy = *max_element(accuracies.begin(), accuracies.end());
    result.mean_tree_depth = 0;
    for (int depth : tree_depths) 
    result.mean_tree_depth += depth;
    result.mean_tree_depth /= tree_depths.size();
    result.mean_node_count = 0;
    for (int nodes : node_counts) 
    result.mean_node_count += nodes;
    result.mean_node_count /= node_counts.size();
    result.actual_node_count = node_counts.empty() ? 0 : node_counts[0]; 
    result.actual_depth = tree_depths.empty() ? 0 : tree_depths[0]; 
    result.average_training_time = 0;
    for (double time : training_times) result.average_training_time += time;
    result.average_training_time /= training_times.size();
    result.testing_time = 0;
    for (double time : testing_times) result.testing_time += time;
    result.testing_time /= testing_times.size();
    return result;
}

void save_results_to_csv(const vector<REPORT_GENERATION>& results, const string& output_file) 
{
    ofstream fout(output_file,ios::app);
    if (!fout.is_open()) {
        cout << "##### Could not create output file: " << output_file << endl;
        return;
    }
    fout << "Dataset_File,Criteria,Actual_Depth,Pruning_Depth,Iteration_Count,Mean_Accuracy,Min_Accuracy,Max_Accuracy,Mean_Tree_Depth,Mean_Node_Count,Actual_Node_Count,Average_Training_Time,Testing_Time,Successful_Iterations" << endl;
   for (const auto& result : results) {
        fout << result.dataset_file << ","
             << result.criteria << ","
             << result.actual_depth << ","
             << result.pruning_depth << ","
             << result.iteration_count << ","
             << fixed << setprecision(6) << result.mean_accuracy << ","
             << result.min_accuracy << ","
             << result.max_accuracy << ","
             << result.mean_tree_depth << ","
             << result.mean_node_count << ","
             << result.actual_node_count << ","
             << result.average_training_time << ","
             << result.testing_time << ","
             << result.successful_iterations << endl;
    }
    
    fout.close();
    cout << "Results successfully saved to: " << output_file << endl;
}

void report_generation() 
{
    vector<string> datasets = { "../adult.data"};
    vector<string> criteria = {"IG","IGR","NWIG"};
    vector<int> depths = {0,1,2,3,4,5,6,7,10};
    
    vector<REPORT_GENERATION> all_results;
    
    if(PRINT)
    {
    cout << "Starting Testing experiments..." << endl;
    cout << "Datasets: " << datasets.size() << endl;
    cout << "Criteria: " << criteria.size() << endl;
    cout << "Depths: " << depths.size() << endl;
    cout << "Total experiments: " << (datasets.size() * criteria.size() * depths.size()) << endl;
    }
    int experiment_count = 0;
    int total_experiments = datasets.size() * criteria.size() * depths.size();
    for (const string& dataset : datasets) 
    {
        for (const string& criterion : criteria) 
        {
            for (int depth : depths) 
            {
                experiment_count++;
                cout << "\n" << string(80, '=') << endl;
                cout << "Experiment " << experiment_count << "/" << total_experiments << endl;
                cout << "Dataset: " << dataset << ", Criterion: " << criterion << ", Depth: " << depth << endl;
                cout << string(80, '=') << endl;
                REPORT_GENERATION result = run_experiment(dataset, criterion, depth);
                all_results.push_back(result);
                cout << "\nExperiment completed!" << endl;
                cout << "Mean Accuracy: " << fixed << setprecision(4) << result.mean_accuracy << endl;
                cout << "Successful Iterations: " << result.successful_iterations << "/" << ITERATIONS << endl;
            }
        }
    }
    string output_file = "Test_results.csv";
    save_results_to_csv(all_results, output_file);
    cout << "\n" << string(10, '=') << endl;
    cout << "Testing EXPERIMENT SUMMARY" << endl;
    cout << string(10, '=') << endl;
    cout << "Total experiments completed: " << all_results.size() << endl;
    cout << "Results saved to: " << output_file << endl;
    for (const string& dataset : datasets) 
    {
        cout << "\nBest results for " << dataset << ":" << endl;
        double best_accuracy = 0;
        REPORT_GENERATION best_result;
        for (const auto& result : all_results) {
            if (result.dataset_file == dataset && result.mean_accuracy > best_accuracy) 
            {
                best_accuracy = result.mean_accuracy;
                best_result = result;
            }
        }
        
        if (best_accuracy > 0) 
        {
            cout << "  Criterion: " << best_result.criteria << endl;
            cout << "  Depth: " << best_result.pruning_depth << endl;
            cout << "  Mean Accuracy: " << fixed << setprecision(6) << best_result.mean_accuracy << endl;
            cout << "  Mean Tree Depth: " << best_result.mean_tree_depth << endl;
            cout << "  Mean Node Count: " << best_result.mean_node_count << endl;
        }
    }
    cout << "\nAll experiments completed successfully!" << endl;
}
void individual_run(int argc, char* argv[])
{
        if (argc != 3) {
        cout << "Usage: " << argv[0] << " <criterion> <maxDepth>" << endl;
        cout << "Criterion: IG, IGR, or NWIG" << endl;
        cout << "maxDepth: 0 for no pruning, positive integer for depth limit" << endl;
        //cout << "dataset_file: path to the CSV dataset file" << endl;
        return ;
    }
    string criterion = argv[1];
    int max_depth = stoi(argv[2]);
    string dataset_file = "../adult.data";
    if (criterion != "IG" && criterion != "IGR" && criterion != "NWIG" && criterion!="GINI" && criterion!="IGP") {
        cout << "Invalid criterion. Use IG, IGR, or NWIG." << endl;
        return ;
    }
    if (max_depth < 0) 
    {
        cout << "Invalid max depth. Use 0 for no pruning or positive integer." << endl;
        return ;
    }

    ifstream fin(dataset_file);
    if (!fin.is_open()) 
    {
        cout << "Error opening dataset file: " << dataset_file << endl;
        return ;
    }
    string first_row;
    getline(fin, first_row);
    if(check)
    {
    check_out<<first_row<<endl;
    check_out<<SPLITTING<<endl;
    }
    TAKING_INPUT_DATA_SET input_processor;
    bool is_header = !input_processor.is_first_row_contain_numeric_data(first_row);
    vector<string> attributes = input_processor.get_attribute_list();
    /*for(int i=0;i<attributes.size();i++)
    {
        if(attributes[i]=="Id")
        {
            index=i;
            break;
        }
    }
    cout<<"Index "<<index<<endl;*/
    
    if(check)
    {
        check_out<<"Attribute of the dataset : "<<endl;
        for(int i=0;i<attributes.size();i++)
        {
            check_out<<attributes[i]<<endl;
        }
        check_out<<SPLITTING<<endl;
    }

    if (PRINT) 
    {
        cout << "First line is " << (is_header ? "a header." : "data.") << endl;
        cout << "Attributes: ";
        for (const string& attr : attributes) 
        {
            cout << attr << " ";
        }
        cout << endl;
    }
    
    vector<vector<string>> raw_data;
    if (!is_header) 
    {
        raw_data.push_back(get_splitted_values(first_row));
    }
    
    string line;
    while (getline(fin, line)) 
    {
        if (!line.empty()) 
        {
            raw_data.push_back(get_splitted_values(line));
        }
    }
    fin.close();
    // if(check)
    // {
    //     check_out<<"Showing the raw data "<<endl;
    //     for(int i=0;i<raw_data.size();i++)
    //     {
    //         check_out<<"ROW "<<i<<endl;
    //         for(int j=0;j<raw_data[i].size();j++)
    //         {
    //             check_out<<raw_data[i][j]<<"\t";
    //         }
    //         check_out<<endl;
    
    //     }
    //     check_out<<SPLITTING<<endl;

    // }
    
    if (raw_data.empty()) 
    {
        cout << "No data found in the dataset." << endl;
        return ;
    }
    
    vector<unordered_map<string, string>> dataset = convert_to_map_format(raw_data, attributes);

    
    if (PRINT) 
    {
        cout << "Dataset loaded successfully!" << endl;
        cout << "Dataset size: " << dataset.size() << endl;
        cout << "Attributes count: " << attributes.size() << endl;
        cout << "Train set size: " << int(dataset.size() * SPLIT_RATIO) << endl;
        cout << "Test set size: " << int(dataset.size() * (1 - SPLIT_RATIO)) << endl;
        
        cout << "\nFirst 5 rows of data:" << endl;
        for (int i = 0; i < min(5, (int)dataset.size()); i++) 
        {
            for (const auto& attr : attributes) 
            {
                cout << dataset[i][attr] << " | ";
            }
            cout << endl;
        }
    }
    string target_attribute = attributes.back();
    if(check)
    {
        check_out<<target_attribute<<endl;
        check_out<<SPLITTING<<endl;

    }
    vector<double> accuracies;
    vector<int> tree_depths;
    vector<int> node_counts;
    random_device rd;
    mt19937 gen(rd());
    cout << "\n Running " << ITERATIONS <<" iterations "<< endl;
    cout << "Criterion: " << criterion << ", Max Depth: " << max_depth << endl;
    cout << "Target attribute: " << target_attribute << endl;
    int successful_iterations = 0;
    
    for (int iteration = 0; iteration < 1; iteration++) 
    {
        shuffle(dataset.begin(), dataset.end(), gen);
        int train_size = dataset.size() * SPLIT_RATIO;
        vector<unordered_map<string, string>> train_data(dataset.begin(), dataset.begin() + train_size);
       
        vector<unordered_map<string, string>> test_data(dataset.begin() + train_size, dataset.end());
          
        DECISION_TREE tree;
        tree.set_criteria(criterion);
        tree.set_max_depth(max_depth);
        
        bool fit_success = tree.fit(target_attribute, train_data);

        /*CrossValidator cv(tree);
        cv.compare_criteria_with_cv(dataset,target_attribute);*/

        
        if (!fit_success) 
        {
            cout << "##### Failed to fit decision tree in iteration " << iteration + 1 << endl;
            continue;
        }
        tree.get_confusion_matrix(test_data);
        double accuracy = tree.evaluate_correct_prediction(test_data);
        accuracies.push_back(accuracy);
        int actual_depth = tree.get_actual_depth();
        int node_count = tree.get_node_count();
        tree_depths.push_back(actual_depth);
        node_counts.push_back(node_count);
        successful_iterations++;
        cout << "Iteration " << (iteration + 1) << ": Accuracy = " << fixed << setprecision(4) 
             << accuracy << ", Depth = " << actual_depth << ", Nodes = " << node_count << endl;

        if (iteration == 0 && PRINT) 
        {
            cout << "\nDecision Tree (First Iteration)" << endl;
            tree.print_tree();
        }
    }
    
    if (successful_iterations == 0) 
    {
        cout << "##### No successful iterations. Check your dataset and target attribute." << endl;
        return ;
    }


    print_results(criterion, max_depth, accuracies, tree_depths, node_counts);
    string output_file = "results.txt";
    ofstream fout(output_file);
    if (fout.is_open()) 
    {
        fout << "Criterion: " << criterion << endl;
        fout << "Max Depth: " << max_depth << endl;
        fout << "Dataset: " << dataset_file << endl;
        fout << "Iterations: " << ITERATIONS << endl;
        fout << "Successful Iterations: " << successful_iterations << endl;
        fout << "\nResults:" << endl;
        for (int i = 0; i < accuracies.size(); i++) 
        {
            fout << "Iteration " << (i + 1) << ": Accuracy=" << fixed << setprecision(4) 
                 << accuracies[i] << ", Depth=" << tree_depths[i] 
                 << ", Nodes=" << node_counts[i] << endl;
        }

        double mean_accuracy = 0;
        double mean_depth = 0, mean_nodes = 0;
        
        for (double acc : accuracies) 
        mean_accuracy += acc;
        mean_accuracy /= accuracies.size();
        for (int depth : tree_depths) 
        mean_depth += depth;
        mean_depth /= tree_depths.size();
        for (int nodes : node_counts) 
        mean_nodes += nodes;
        mean_nodes /= node_counts.size();
        
        fout << "\nResult:" << endl;
        fout << "Mean Accuracy: " << mean_accuracy<< endl;
        fout << "Mean Tree Depth: " << mean_depth << endl;
        fout << "Mean Node Count: " << mean_nodes << endl;
        fout << "Min Accuracy: " << *min_element(accuracies.begin(), accuracies.end()) << endl;
        fout << "Max Accuracy: " << *max_element(accuracies.begin(), accuracies.end()) << endl;
        
        fout.close();
        cout << "Results successfully saved to: " << output_file << endl;
    } else {
        cout << "##### Could not create output file: " << output_file << endl;
    }
    
}


int main(int argc, char* argv[]) {
    if (argc == 1) {
        report_generation();
    } else {
        individual_run(argc, argv);
        
    }
    
    return 0;
}