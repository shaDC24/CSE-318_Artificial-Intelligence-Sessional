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
#include <set>
#include "DECISION_TREE.cpp"

using namespace std;
using namespace std::chrono;
class RANDOM_FOREST {
private:
    vector<DECISION_TREE*> trees;
    int num_trees;
    int max_depth;
    string y_attribute_name;
    mt19937 rng;
    
public:
    RANDOM_FOREST(int T, int depth) : num_trees(T), max_depth(depth), rng(random_device{}()) {
        trees.reserve(T);
    }
    
    ~RANDOM_FOREST() {
        for(auto* tree : trees) {
            delete tree;
        }
    }
    
    vector<unordered_map<string, string>> bootstrap_sample(
        const vector<unordered_map<string, string>>& data) {
        
        vector<unordered_map<string, string>> bootstrap_data;
        bootstrap_data.reserve(data.size());
        
        uniform_int_distribution<int> dist(0, data.size() - 1);
        
        for(int i = 0; i < data.size(); i++) {
            int random_idx = dist(rng);
            bootstrap_data.push_back(data[random_idx]);
        }
        
        return bootstrap_data;
    }
    
    // Create test set by randomly selecting N/4 examples without replacement
    pair<vector<unordered_map<string, string>>, vector<unordered_map<string, string>>> 
    create_train_test_split(const vector<unordered_map<string, string>>& data) {
        
        int test_size = data.size() / 4;
        set<int> test_indices;
        
        uniform_int_distribution<int> dist(0, data.size() - 1);
        
        // Select test indices without replacement
        while(test_indices.size() < test_size) {
            test_indices.insert(dist(rng));
        }
        
        vector<unordered_map<string, string>> train_data, test_data;
        
        for(int i = 0; i < data.size(); i++) {
            if(test_indices.count(i)) {
                test_data.push_back(data[i]);
            } else {
                train_data.push_back(data[i]);
            }
        }
        
        return make_pair(train_data, test_data);
    }
    
    // Train the Random Forest
    bool fit(const string& y_attribute, 
             const vector<unordered_map<string, string>>& training_data,
             const string& criteria = "IG") {
        
        if(training_data.empty()) {
            cout << "Training data is empty!" << endl;
            return false;
        }
        
        y_attribute_name = y_attribute;
        
        cout << "Training Random Forest with " << num_trees << " trees..." << endl;
        
        // Train each tree on a bootstrap sample
        for(int t = 0; t < num_trees; t++) {
            cout << "Training tree " << (t + 1) << "/" << num_trees << endl;
            
            // Create bootstrap sample
            vector<unordered_map<string, string>> bootstrap_data = bootstrap_sample(training_data);
            
            // Create and train decision tree
            DECISION_TREE* tree = new DECISION_TREE();
            tree->set_criteria(criteria);
            tree->set_max_depth(max_depth);
            
            if(!tree->fit(y_attribute, bootstrap_data)) {
                cout << "Failed to train tree " << (t + 1) << endl;
                delete tree;
                return false;
            }
            
            trees.push_back(tree);
        }
        
        cout << "Random Forest training completed!" << endl;
        return true;
    }
    
    // Predict using majority voting
    string predict(const unordered_map<string, string>& instance) const {
        if(trees.empty()) {
            return "";
        }
        
        unordered_map<string, int> votes;
        
        // Get prediction from each tree
        for(const auto* tree : trees) {
            string prediction = tree->predict(instance);
            if(!prediction.empty()) {
                votes[prediction]++;
            }
        }
        
        // Return majority vote
        string best_prediction = "";
        int max_votes = 0;
        
        for(const auto& vote : votes) {
            if(vote.second > max_votes) {
                max_votes = vote.second;
                best_prediction = vote.first;
            }
        }
        
        return best_prediction;
    }
    
    // Evaluate Random Forest performance
    double evaluate(const vector<unordered_map<string, string>>& test_data) const {
        if(test_data.empty()) {
            cout << "Test data is empty!" << endl;
            return 0.0;
        }
        
        int correct = 0;
        int total_valid = 0;
        
        for(const auto& instance : test_data) {
            auto it = instance.find(y_attribute_name);
            if(it == instance.end()) {
                continue;
            }
            
            string predicted = predict(instance);
            string actual = it->second;
            
            if(PRINT || MUST) {
                cout << "Predicted: " << predicted << " --------------- Actual: " << actual << endl;
            }
            
            if(!predicted.empty() && predicted == actual) {
                correct++;
            }
            total_valid++;
        }
        
        double accuracy = (total_valid == 0) ? 0.0 : (double)correct / total_valid;
        return accuracy;
    }
    
    // Get individual tree predictions for analysis
    vector<string> get_all_predictions(const unordered_map<string, string>& instance) const {
        vector<string> predictions;
        predictions.reserve(trees.size());
        
        for(const auto* tree : trees) {
            predictions.push_back(tree->predict(instance));
        }
        
        return predictions;
    }
    
    // Get forest statistics
    void print_forest_stats() const {
        cout << "Random Forest Statistics:" << endl;
        cout << "Number of trees: " << trees.size() << endl;
        cout << "Max depth per tree: " << max_depth << endl;
        
        int total_nodes = 0;
        for(const auto* tree : trees) {
            total_nodes += tree->get_node_count();
        }
        
        cout << "Average nodes per tree: " << (trees.empty() ? 0 : (double)total_nodes / trees.size()) << endl;
    }
};

// Main function to demonstrate usage
int main(int argc, char* argv[]) {
    if(argc < 3) {
        cout << "Usage: " << argv[0] << " <number_of_trees> <max_depth> [input_file] [criteria]" << endl;
        cout << "Example: " << argv[0] << " 10 5 data.csv IG" << endl;
        return 1;
    }
    
    int T = atoi(argv[1]);           // Number of trees
    int max_depth = atoi(argv[2]);   // Maximum depth per tree
    string input_file = (argc > 3) ? argv[3] : "../adult.data";
    string criteria = (argc > 4) ? argv[4] : "IG";
    
    cout << "Random Forest Parameters:" << endl;
    cout << "Number of trees (T): " << T << endl;
    cout << "Maximum depth: " << max_depth << endl;
    cout << "Criteria: " << criteria << endl;
    cout << "Input file: " << input_file << endl;
    cout << "=================================" << endl;
    
    // Load your data here - this is a placeholder
    // You'll need to implement data loading based on your file format
    vector<unordered_map<string, string>> data;
    
    // Example of loading data (you'll need to adapt this to your data format)
    
    ifstream file(input_file);
    string line;
    vector<string> headers;
    bool first_line = true;
    
    while(getline(file, line)) {
        if(first_line) {
            // Parse headers
            first_line = false;
            continue;
        }
        
        // Parse data line and add to data vector
        unordered_map<string, string> instance;
        // ... parsing logic ...
        data.push_back(instance);
    }
    
    if(data.empty()) {
        cout << "No data loaded. Please implement data loading logic." << endl;
        return 1;
    }
    
    // Create Random Forest
    RANDOM_FOREST forest(T, max_depth);
    
    // Split data into train and test
    auto train_test_split = forest.create_train_test_split(data);
    vector<unordered_map<string, string>> train_data = train_test_split.first;
    vector<unordered_map<string, string>> test_data = train_test_split.second;
    
    cout << "Training data size: " << train_data.size() << endl;
    cout << "Test data size: " << test_data.size() << endl;
    
    // Train the Random Forest
    string y_attribute = "class"; // Change this to your target attribute name
    
    if(!forest.fit(y_attribute, train_data, criteria)) {
        cout << "Failed to train Random Forest!" << endl;
        return 1;
    }
    
    // Evaluate on test data
    double accuracy = forest.evaluate(test_data);
    
    cout << "=================================" << endl;
    cout << "Random Forest Results:" << endl;
    cout << "Test Accuracy: " << (accuracy * 100.0) << "%" << endl;
    
    forest.print_forest_stats();
    
    return 0;
}